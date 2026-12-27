"""Loads what the monthly statement of the site is made of."""

from datetime import datetime, timezone

from asyncpg import Pool

from src.billing import CounterReading, month_bounds, monthly_statement
from src.database.repository import SettingsRepository
from src.database.standstill import StandstillRepository


class BillingRepository:
    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_monthly_statement(self, month: str, now: datetime | None = None) -> dict:
        settings = SettingsRepository(self.pool)
        site = await settings.get_site_connection()
        rate = (await settings.get_settings())["energy_price_kwh"]
        start, end = month_bounds(month)
        statement = monthly_statement(
            month,
            await self._get_readings(site["meter_ids"], start, end),
            site["contracted_power_kw"],
            rate,
            now or datetime.now(timezone.utc),
            await StandstillRepository(self.pool).get_standstills(start, end),
        )
        names = await self._get_names(site["meter_ids"])
        for meter in statement["meters"]:
            meter["name"] = names.get(meter["meter_id"], "")
        return statement

    async def _get_names(self, meter_ids: list[int]) -> dict[int, str]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("SELECT id, name FROM meters_config WHERE id = ANY($1::int[])", meter_ids)
        return {r["id"]: r["name"] for r in rows}

    async def _get_readings(
        self, meter_ids: list[int], start: datetime, end: datetime
    ) -> dict[int, list[CounterReading]]:
        """Readings of the period and, for each meter, the nearest one before and after it."""
        query = """
            WITH bounds AS (
                SELECT m.id,
                       COALESCE((SELECT MAX(time) FROM measurements
                                 WHERE meter_id = m.id AND time <= $2
                                   AND active_energy_import_kwh IS NOT NULL), $2) AS first,
                       COALESCE((SELECT MIN(time) FROM measurements
                                 WHERE meter_id = m.id AND time >= $3
                                   AND active_energy_import_kwh IS NOT NULL), $3) AS last
                FROM unnest($1::int[]) AS m(id)
            )
            SELECT r.meter_id, r.time, r.active_energy_import_kwh,
                   r.reactive_energy_ind_kvarh, r.reactive_energy_cap_kvarh
            FROM bounds b
            JOIN measurements r ON r.meter_id = b.id AND r.time BETWEEN b.first AND b.last
            WHERE r.active_energy_import_kwh IS NOT NULL
            ORDER BY r.meter_id, r.time
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_ids, start, end)
        readings: dict[int, list[CounterReading]] = {i: [] for i in meter_ids}
        for r in rows:
            readings[r["meter_id"]].append(CounterReading(*tuple(r)[1:]))
        return readings
