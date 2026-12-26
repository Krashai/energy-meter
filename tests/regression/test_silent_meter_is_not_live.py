"""The live view showed the last power of a meter that had been silent for days as current."""

from src.database.repository import MeterRepository


async def test_old_reading_is_not_shown_as_current(admin_client, test_db_pool):
    ids = [(await admin_client.post("/meters", json={
        "name": f"live-{n}", "ip_address": f"10.9.14.{n}", "contracted_power_kw": 100})).json()["id"]
        for n in (1, 2)]
    repo = MeterRepository(test_db_pool)
    try:
        await test_db_pool.execute(
            "INSERT INTO power_readings (time, meter_id, active_power_kw, thd_voltage_l1) VALUES "
            "(NOW() - INTERVAL '3 days', $1, 80, 12), (NOW(), $2, 50, 12)", *ids)
        events = {e.meter_id: e for e in await repo.get_topology_snapshot()}
        harmonics = [await repo.get_latest_harmonic_reading(i) for i in ids]
    finally:
        for meter_id in ids:
            await admin_client.delete(f"/meters/{meter_id}")
    silent, live = (events[i] for i in ids)
    assert (silent.is_stale, silent.power_kw, silent.thd_voltage_l1) == (True, 0.0, None)
    assert (live.is_stale, live.power_kw) == (False, 50.0)
    assert harmonics[0] is None and harmonics[1]["thd_voltage_l1"] == 12
