"""A monthly report scanned every raw power reading even when the archive already held all
peaks. Raw readings must still fill in peaks that the archive does not have."""

from datetime import datetime, timedelta, timezone

from ._report_data import add_counter_series, report

# Recent on purpose: the retention job drops raw readings older than 30 days at any moment
DAY = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=2)


async def test_archived_peak_wins_and_a_missing_one_comes_from_raw_readings(
        admin_client, test_db_pool):
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.12.1", DAY,
                                     [float(i) for i in range(9)])
    await test_db_pool.execute(
        "INSERT INTO power_readings (time, meter_id, active_power_kw) VALUES ($1, $3, 70), ($2, $3, 80)",
        DAY + timedelta(minutes=20), DAY + timedelta(minutes=80), meter)
    try:
        only_raw = await report(admin_client, [meter], DAY, DAY + timedelta(hours=2), "1h")
        await test_db_pool.execute(
            "UPDATE measurements SET max_power_15min_kw = 90 WHERE meter_id = $1 AND time <= $2",
            meter, DAY + timedelta(hours=1))
        mixed = await report(admin_client, [meter], DAY, DAY + timedelta(hours=2), "1h")
        await test_db_pool.execute(
            "UPDATE measurements SET max_power_15min_kw = 90 WHERE meter_id = $1", meter)
        archived = await report(admin_client, [meter], DAY, DAY + timedelta(hours=2), "1h")
    finally:
        await admin_client.delete(f"/meters/{meter}")
    peaks = [[p["max_power_kw"] for p in r["data"]] for r in (only_raw, mixed, archived)]
    assert peaks == [[70.0, 80.0], [90.0, 80.0], [90.0, 90.0]]
