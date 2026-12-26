"""Shared helper: meters with hand-made 15-minute counter readings."""

from datetime import datetime, timedelta


async def add_counter_series(admin_client, pool, ip: str, start: datetime, counters: list[float]) -> int:
    response = await admin_client.post("/meters", json={
        "name": f"rep-{ip}", "ip_address": ip, "contracted_power_kw": 100,
    })
    meter_id = response.json()["id"]
    await pool.executemany(
        "INSERT INTO measurements (time, meter_id, active_energy_import_kwh) VALUES ($1, $2, $3)",
        [(start + timedelta(minutes=15 * i), meter_id, value) for i, value in enumerate(counters)],
    )
    return meter_id


async def report(admin_client, meter_ids, date_from, date_to, granularity) -> dict:
    response = await admin_client.post("/reports/generate", json={
        "meter_ids": meter_ids, "date_from": date_from.isoformat(), "date_to": date_to.isoformat(),
        "granularity": granularity, "rate_pln_per_kwh": 1.0,
    })
    assert response.status_code == 200, response.text
    return response.json()
