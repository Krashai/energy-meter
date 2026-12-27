"""Average power of every 15 minutes, computed from the archived energy counters."""

from datetime import datetime

from asyncpg import Pool


async def get_quarter_power(
    pool: Pool, meter_ids: list[int], start: datetime, end: datetime
) -> dict[int, dict[datetime, float]]:
    """
    Power in kW by meter and by the start of the quarter, for quarters starting in [start, end).

    Quarters next to a gap in the archive are left out: the energy used during the gap must not
    pass for the power of one quarter. So are counter resets (a replaced meter).
    """
    query = """
        SELECT meter_id, quarter, 4 * delta_kwh AS power_kw
        FROM (
            SELECT meter_id,
                   time - interval '15 minutes' AS quarter,
                   active_energy_import_kwh
                       - LAG(active_energy_import_kwh) OVER w AS delta_kwh,
                   time - LAG(time) OVER w AS elapsed
            FROM measurements
            WHERE meter_id = ANY($1::int[]) AND time >= $2 AND time <= $3
            WINDOW w AS (PARTITION BY meter_id ORDER BY time)
        ) deltas
        WHERE elapsed = interval '15 minutes' AND delta_kwh >= 0
    """
    async with pool.acquire() as conn:
        rows = await conn.fetch(query, meter_ids, start, end)
    power: dict[int, dict[datetime, float]] = {}
    for row in rows:
        power.setdefault(row["meter_id"], {})[row["quarter"]] = row["power_kw"]
    return power
