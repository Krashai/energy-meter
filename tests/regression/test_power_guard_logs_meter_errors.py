"""An error while processing one meter was only counted, never logged, so the cause of
missing readings could not be found."""

import asyncio

from src.loops import power_guard


async def test_reason_of_a_failed_meter_is_logged(admin_client, test_db_pool, monkeypatch):
    logged = []

    async def broken(*args):
        raise ValueError("boom")

    monkeypatch.setattr(power_guard, "process_meter", broken)
    monkeypatch.setattr(power_guard.logger, "error", lambda event, **kw: logged.append((event, kw)))
    meter_id = (await admin_client.post("/meters", json={
        "name": "broken", "ip_address": "10.9.15.1", "contracted_power_kw": 10})).json()["id"]
    try:
        try:
            await asyncio.wait_for(power_guard.power_guard_loop(test_db_pool), 1)
        except asyncio.TimeoutError:
            pass
    finally:
        await admin_client.delete(f"/meters/{meter_id}")
    assert ("power_guard_meter_exception", {"meter_name": "broken", "error": "boom"}) in logged
