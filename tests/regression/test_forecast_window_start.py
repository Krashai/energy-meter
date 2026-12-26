"""From the second reading on, energy used between the start of the 15-minute window and
the first reading was left out, so the forecast (and the alert level) came out too low."""

from datetime import datetime, timedelta, timezone

import pytest

from src.database.repository import MeasurementRepository


@pytest.mark.parametrize("readings", [1, 2, 5])
async def test_constant_power_gives_the_same_energy_for_any_number_of_readings(
        admin_client, test_db_pool, readings):
    r = await admin_client.post("/meters", json={
        "name": "forecast", "ip_address": "10.9.5.1", "contracted_power_kw": 100})
    meter_id = r.json()["id"]
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(minutes=10)
    try:
        await test_db_pool.executemany(
            "INSERT INTO power_readings (time, meter_id, active_power_kw) VALUES ($1, $2, 90)",
            [(now - timedelta(minutes=5) + timedelta(seconds=20 * i), meter_id)
             for i in range(readings)])
        energy = await MeasurementRepository(test_db_pool).calculate_energy_in_window(
            meter_id, window_start)
    finally:
        await admin_client.delete(f"/meters/{meter_id}")
    assert energy == pytest.approx(90 * 10 / 60, rel=0.01)
