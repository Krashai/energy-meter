"""A root meter reporting THD of voltage but no current crashed the whole EnergyGuard
cycle (round(None)). The README demo data is exactly such a case."""

import pytest

from src.loops.energy_guard import _run_cycle


async def test_root_without_current_does_not_stop_the_cycle(admin_client, test_db_pool):
    ids = {}
    for name, ip in (("no-current", "10.9.4.1"), ("complete", "10.9.4.2")):
        r = await admin_client.post("/meters", json={
            "name": name, "ip_address": ip, "contracted_power_kw": 10})
        ids[name] = r.json()["id"]
    try:
        await test_db_pool.execute(
            "INSERT INTO power_readings (time, meter_id, active_power_kw, thd_voltage_l1) "
            "VALUES (NOW(), $1, 1, 12.0)", ids["no-current"])
        await test_db_pool.execute(
            "INSERT INTO power_readings (time, meter_id, active_power_kw, thd_voltage_l1, "
            "current_avg, thd_current_l1, thd_current_l2, thd_current_l3) "
            "VALUES (NOW(), $1, 1, 12.0, 100, 10, 10, 10)", ids["complete"])

        statuses = await _run_cycle(test_db_pool, thd_threshold=8.0, correlation_window_sec=120)
    finally:
        for meter_id in ids.values():
            await admin_client.delete(f"/meters/{meter_id}")

    assert statuses[ids["complete"]].harmonic_current_a == pytest.approx(10.0)
    assert statuses[ids["no-current"]].is_root_alarmed is True
    assert statuses[ids["no-current"]].harmonic_current_a is None
