"""A reading taken at midnight was counted in both adjacent daily reports, energy was shown
15 minutes late, and energy used during a longer outage vanished between two reports."""

from datetime import datetime, timedelta, timezone

import pytest

from ._report_data import add_counter_series, report

DAY = datetime(2026, 3, 10, tzinfo=timezone.utc)


async def test_adjacent_days_add_up_to_the_true_consumption(admin_client, test_db_pool):
    # constant 100 kW = 25 kWh per quarter, two days and a margin on both sides
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.11.1",
                                     DAY - timedelta(hours=1), [25.0 * i for i in range(201)])
    try:
        days = [await report(admin_client, [meter], DAY + timedelta(days=d),
                             DAY + timedelta(days=d + 1), "1h") for d in (0, 1)]
        until_2359 = await report(admin_client, [meter], DAY,
                                  DAY + timedelta(hours=23, minutes=59), "1h")
    finally:
        await admin_client.delete(f"/meters/{meter}")
    assert [d["total_energy_kwh"] for d in days] == [2400.0, 2400.0]
    assert {p["avg_power_kw"] for p in days[0]["data"]} == {100.0}
    assert len(days[0]["data"]) == 24
    assert until_2359["total_energy_kwh"] == 2400.0  # what the export page sends for a day


async def test_energy_is_shown_when_it_was_used(admin_client, test_db_pool):
    # 25 kWh per quarter between 10:00 and 11:00 only
    counters = [25.0 * min(max(i - 40, 0), 4) for i in range(97)]
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.11.2", DAY, counters)
    try:
        result = await report(admin_client, [meter], DAY, DAY + timedelta(days=1), "1h")
    finally:
        await admin_client.delete(f"/meters/{meter}")
    used = {p["time"][11:16]: p["active_energy_kwh"] for p in result["data"] if p["active_energy_kwh"]}
    assert used == {"10:00": 100.0}


async def test_outage_across_midnight_loses_no_energy(admin_client, test_db_pool):
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.11.3", DAY,
                                     [25.0 * i for i in range(193)])
    await test_db_pool.execute(
        "DELETE FROM measurements WHERE meter_id = $1 AND time >= $2 AND time < $3",
        meter, DAY + timedelta(hours=20), DAY + timedelta(hours=26))
    try:
        days = [await report(admin_client, [meter], DAY + timedelta(days=d),
                             DAY + timedelta(days=d + 1), "1h") for d in (0, 1)]
    finally:
        await admin_client.delete(f"/meters/{meter}")
    assert sum(d["total_energy_kwh"] for d in days) == pytest.approx(4800.0)
