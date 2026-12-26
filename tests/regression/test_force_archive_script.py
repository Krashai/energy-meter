"""scripts/force_archive.py died with an import error, and past that with a TypeError."""

from tests.pac3200_simulator import PAC3200Simulator

from ._scripts import run_script


async def test_force_archive_stores_a_measurement(admin_client, test_db_pool):
    simulator = PAC3200Simulator()
    await simulator.start()
    meter_id = (await admin_client.post("/meters", json={
        "name": "forced", "ip_address": "127.0.0.1", "modbus_port": simulator.port,
        "contracted_power_kw": 100})).json()["id"]
    try:
        code, output = await run_script(test_db_pool, "scripts/force_archive.py")
        assert code == 0, output
        assert await test_db_pool.fetchval(
            "SELECT COUNT(*) FROM measurements WHERE meter_id = $1", meter_id) == 1
    finally:
        await simulator.stop()
        await admin_client.delete(f"/meters/{meter_id}")
