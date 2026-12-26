"""Standstill settings and measurements split into standstills."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from typing import Literal, Sequence

from asyncpg import Pool

from src.standstill import StandstillSchedule, StandstillWindow, weeks_with_production

WeekendKind = Literal["standstill", "production"]

# How far back to look for the usual level of the plant when recognising production
HISTORY_WEEKS = 8

_SCHEDULE_KEY = "standstill_schedule"
_MARK_PREFIX = "standstill_week_"
_UPSERT = """
    INSERT INTO app_settings (key, value, updated_at) VALUES ($1, $2, NOW())
    ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW()
"""


@dataclass(frozen=True)
class Standstill:
    """A standstill and whether the plant worked during it."""

    window: StandstillWindow
    kind: WeekendKind
    marked: bool  # set by the user, not recognised from the measurements


@dataclass(frozen=True)
class MeterEnergy:
    kwh: float
    hours: float  # how much of the window the measurements cover

    @property
    def avg_kw(self) -> float:
        return self.kwh / self.hours


class StandstillRepository:
    def __init__(self, pool: Pool):
        self.pool = pool

    # --- Settings (rows of app_settings) ---

    async def get_schedule(self) -> StandstillSchedule:
        async with self.pool.acquire() as conn:
            value = await conn.fetchval("SELECT value FROM app_settings WHERE key = $1", _SCHEDULE_KEY)
        if value is None:
            return StandstillSchedule()
        start_weekday, start_time, end_weekday, end_time = value.split()
        return StandstillSchedule(
            int(start_weekday), time.fromisoformat(start_time),
            int(end_weekday), time.fromisoformat(end_time),
        )

    async def save_schedule(self, s: StandstillSchedule) -> None:
        value = f"{s.start_weekday} {s.start_time:%H:%M} {s.end_weekday} {s.end_time:%H:%M}"
        async with self.pool.acquire() as conn:
            await conn.execute(_UPSERT, _SCHEDULE_KEY, value)

    async def mark_week(self, week: str, kind: WeekendKind | None) -> None:
        """Overrule the recognition of a weekend; None returns to it."""
        async with self.pool.acquire() as conn:
            if kind is None:
                await conn.execute("DELETE FROM app_settings WHERE key = $1", _MARK_PREFIX + week)
            else:
                await conn.execute(_UPSERT, _MARK_PREFIX + week, kind)

    async def _get_marks(self) -> dict[str, WeekendKind]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT key, value FROM app_settings WHERE starts_with(key, $1)", _MARK_PREFIX)
        return {r["key"].removeprefix(_MARK_PREFIX): r["value"] for r in rows}

    # --- Which weekends had production ---

    async def get_main_meter_ids(self) -> list[int]:
        """Active meters with nothing above them: together they measure the whole plant."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT id FROM meters_config WHERE is_active AND parent_meter_id IS NULL ORDER BY id")
        return [r["id"] for r in rows]

    async def get_standstills(self, start: datetime, end: datetime) -> list[Standstill]:
        """
        Standstills overlapping the period, oldest first, each told apart from production.

        For other reports: give any period and skip or separate those of kind "production".
        """
        schedule = await self.get_schedule()
        windows = schedule.windows(start, end)
        if not windows:
            return []
        hourly = await self.get_hourly_power(
            await self.get_main_meter_ids(),
            windows[0].start - timedelta(weeks=HISTORY_WEEKS), windows[-1].end)
        return await self.classify(windows, hourly, schedule)

    async def classify(
        self,
        windows: Sequence[StandstillWindow],
        hourly_kw: dict[datetime, float],
        schedule: StandstillSchedule,
    ) -> list[Standstill]:
        """Tell the windows apart, by the user's marks first and the hourly power second."""
        marks = await self._get_marks()
        known = schedule.windows(min(hourly_kw), max(hourly_kw) + timedelta(hours=1)) if hourly_kw else []
        production = weeks_with_production(known, hourly_kw)
        return [
            Standstill(
                w, marks.get(w.week) or ("production" if w.week in production else "standstill"),
                marked=w.week in marks)
            for w in windows
        ]

    # --- Measurements ---
    # A reading taken at T closes the interval since the previous reading. A drop of the
    # counter means a replaced meter: that interval is skipped, not counted as zero.

    async def get_hourly_power(
        self, meter_ids: list[int], start: datetime, end: datetime, require_all: bool = False
    ) -> dict[datetime, float]:
        """
        Mean power of the meters together, by hour. Hours that any of them lacks are left out.

        Meters that lack most of the period (silent, newly added) would leave nothing: they are
        not counted, unless `require_all`.
        """
        query = """
            WITH readings AS (
                SELECT meter_id, time, active_energy_import_kwh AS kwh,
                       LAG(time) OVER w AS prev_time,
                       LAG(active_energy_import_kwh) OVER w AS prev_kwh
                FROM measurements
                WHERE meter_id = ANY($1::int[]) AND time >= $2 AND time <= $3
                  AND active_energy_import_kwh IS NOT NULL
                WINDOW w AS (PARTITION BY meter_id ORDER BY time)
            ),
            per_meter AS (
                SELECT time_bucket('1 hour', prev_time) AS hour, meter_id,
                       SUM(kwh - prev_kwh) / SUM(EXTRACT(EPOCH FROM time - prev_time) / 3600) AS kw
                FROM readings
                WHERE kwh >= prev_kwh AND time - prev_time <= INTERVAL '1 hour'
                GROUP BY 1, 2
            ),
            hours AS (SELECT meter_id, COUNT(*) AS n FROM per_meter GROUP BY 1),
            counted AS (SELECT meter_id FROM hours WHERE $4 OR 2 * n >= (SELECT MAX(n) FROM hours))
            SELECT hour, SUM(kw)::float8 AS kw
            FROM per_meter JOIN counted USING (meter_id)
            GROUP BY hour
            HAVING COUNT(*) = CASE WHEN $4 THEN CARDINALITY($1::int[]) ELSE (SELECT COUNT(*) FROM counted) END
            ORDER BY hour
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_ids, start, end, require_all)
        return {r["hour"]: r["kw"] for r in rows}

    async def get_energy(
        self, meter_ids: list[int], windows: Sequence[StandstillWindow]
    ) -> dict[tuple[str, int], MeterEnergy]:
        """Energy of each meter in each window, by (window.week, meter_id)."""
        # A long gap counts only when it lies within the window: energy used across the edge
        # cannot be divided between work and standstill. A short one is divided evenly.
        query = """
            SELECT w.week, i.meter_id,
                   SUM((i.kwh - i.prev_kwh) * p.share)::float8 AS kwh,
                   SUM(EXTRACT(EPOCH FROM i.time - i.prev_time) * p.share / 3600)::float8 AS hours
            FROM unnest($2::text[], $3::timestamptz[], $4::timestamptz[]) AS w(week, start, stop)
            CROSS JOIN LATERAL (
                SELECT meter_id, time, active_energy_import_kwh AS kwh,
                       LAG(time) OVER o AS prev_time,
                       LAG(active_energy_import_kwh) OVER o AS prev_kwh
                FROM measurements
                WHERE meter_id = ANY($1::int[])
                  AND time >= w.start - INTERVAL '1 hour' AND time <= w.stop + INTERVAL '1 hour'
                  AND active_energy_import_kwh IS NOT NULL
                WINDOW o AS (PARTITION BY meter_id ORDER BY time)
            ) i
            CROSS JOIN LATERAL (
                SELECT EXTRACT(EPOCH FROM LEAST(i.time, w.stop) - GREATEST(i.prev_time, w.start))
                       / EXTRACT(EPOCH FROM i.time - i.prev_time) AS share
            ) p
            WHERE i.kwh >= i.prev_kwh AND i.time > w.start AND i.prev_time < w.stop
              AND (i.time - i.prev_time <= INTERVAL '1 hour'
                   OR (i.prev_time >= w.start AND i.time <= w.stop))
            GROUP BY w.week, i.meter_id
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                query, meter_ids, [w.week for w in windows],
                [w.start for w in windows], [w.end for w in windows])
        return {(r["week"], r["meter_id"]): MeterEnergy(r["kwh"], r["hours"]) for r in rows}
