"""The source of harmonics was called a victim about two minutes after it started, although
it was still running and the alarm was still active. The board above it, which only carries
its current, was called a culprit as well."""

import pytest_asyncio

from src.loops.energy_guard import _run_cycle


@pytest_asyncio.fixture
async def tree(admin_client):
    """root -> board -> machine, and root -> other"""
    ids = {}
    for name, ip, parent in (("root", "10.9.5.1", None), ("board", "10.9.5.2", "root"),
                             ("machine", "10.9.5.3", "board"), ("other", "10.9.5.4", "root")):
        r = await admin_client.post("/meters", json={
            "name": f"guard-{name}", "ip_address": ip, "contracted_power_kw": 100,
            "parent_meter_id": ids.get(parent)})
        ids[name] = r.json()["id"]
    yield ids
    for meter_id in reversed(ids.values()):
        await admin_client.delete(f"/meters/{meter_id}")


async def cycle(pool, ids, culprits, thd_u, start_kw, end_kw):
    """One analysis of a window in which board and machine go from start_kw to end_kw."""
    await pool.execute("DELETE FROM power_readings WHERE meter_id = ANY($1)", list(ids.values()))
    for name, meter_id in ids.items():
        steady = name in ("root", "other")
        for age, kw in ((60, start_kw), (1, end_kw)):
            kw = 20.0 if steady else kw
            await pool.execute(
                "INSERT INTO power_readings (time, meter_id, active_power_kw, current_avg, "
                "thd_voltage_l1, thd_current_l1) "
                "VALUES (NOW() - $1 * INTERVAL '1 second', $2, $3, $4, $5, 20)",
                age, meter_id, kw, kw * 2, thd_u)
    statuses = await _run_cycle(pool, 8.0, 120, culprits)
    return {name for name, meter_id in ids.items()
            if meter_id in statuses and statuses[meter_id].is_culprit}


async def test_the_source_stays_the_culprit_until_the_alarm_ends(tree, test_db_pool):
    culprits = {}
    assert await cycle(test_db_pool, tree, culprits, 12.0, 10, 10) == set()
    assert await cycle(test_db_pool, tree, culprits, 12.0, 10, 30) == {"machine"}
    # runs steadily, the alarm goes on
    assert await cycle(test_db_pool, tree, culprits, 12.0, 30, 30) == {"machine"}
    # the alarm ends; the next one starts without the old culprit
    assert await cycle(test_db_pool, tree, culprits, 3.0, 30, 30) == set()
    assert await cycle(test_db_pool, tree, culprits, 12.0, 30, 30) == set()


async def test_a_board_is_the_culprit_when_nothing_below_it_is(tree, test_db_pool):
    machine = tree.pop("machine")  # reports no readings
    try:
        assert await cycle(test_db_pool, tree, {}, 12.0, 10, 30) == {"board"}
    finally:
        tree["machine"] = machine
