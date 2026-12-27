"""Queries behind the Power Guard screen. Read-only: the loop in src/loops/power_guard.py
stores the readings and raises the alarms."""

from datetime import datetime, timedelta

from asyncpg import Pool

QUARTER = timedelta(minutes=15)


class PowerGuardRepository:
    """Readings of the current quarter-hour and the finished quarters of a month."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_readings(
        self, meter_ids: list[int], start: datetime, end: datetime
    ) -> dict[int, list[tuple[datetime, float]]]:
        """Return (time, kW) of every reading in the period, oldest first, by meter."""
        query = """
            SELECT meter_id, time, active_power_kw
            FROM power_readings
            WHERE meter_id = ANY($1::int[]) AND time >= $2 AND time <= $3
            ORDER BY time
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_ids, start, end)
        readings: dict[int, list[tuple[datetime, float]]] = {id_: [] for id_ in meter_ids}
        for row in rows:
            readings[row["meter_id"]].append((row["time"], row["active_power_kw"]))
        return readings

    async def get_average_power(
        self, meter_ids: list[int], start: datetime, end: datetime
    ) -> dict[int, float]:
        """Return the average power of every meter that has readings in the period."""
        query = """
            SELECT meter_id, AVG(active_power_kw) AS kw
            FROM power_readings
            WHERE meter_id = ANY($1::int[]) AND time >= $2 AND time <= $3
            GROUP BY meter_id
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_ids, start, end)
        return {row["meter_id"]: row["kw"] for row in rows}

    async def get_quarters(
        self, meter_ids: list[int], start: datetime, end: datetime
    ) -> list[tuple[datetime, float]]:
        """
        Return (start of the quarter, average kW of all the meters together), oldest first.

        Taken from the energy counters, like the bill, and not from the power readings.
        A quarter is left out when any of the meters misses its reading at either end:
        after an outage the counter only gives the average of the whole outage.
        """
        query = """
            WITH readings AS (
                SELECT time, meter_id, active_energy_import_kwh AS kwh,
                       LAG(time) OVER w AS previous_time,
                       LAG(active_energy_import_kwh) OVER w AS previous_kwh
                FROM measurements
                WHERE meter_id = ANY($1::int[]) AND time >= $2 AND time <= $3
                  AND time = time_bucket('15 minutes', time)  -- skip readings taken by hand
                WINDOW w AS (PARTITION BY meter_id ORDER BY time)
            )
            SELECT previous_time AS start, SUM(kwh - previous_kwh) * 4 AS avg_kw
            FROM readings
            WHERE time - previous_time = INTERVAL '15 minutes'
              AND kwh >= previous_kwh  -- lower = counter reset
            GROUP BY previous_time
            HAVING COUNT(*) = cardinality($1::int[])
            ORDER BY previous_time
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_ids, start, end)
        return [(row["start"], row["avg_kw"]) for row in rows]
