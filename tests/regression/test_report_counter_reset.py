"""A counter reset (replaced meter) in one meter erased the consumption of the whole
group in that bucket, because negative deltas were clamped only after summing."""

from datetime import datetime, timedelta, timezone

import pytest

from ._report_data import add_counter_series, report


@pytest.mark.parametrize("granularity", ["15m", "1h", "1d"])
async def test_reset_of_one_meter_does_not_erase_the_others(admin_client, test_db_pool, granularity):
    start = datetime(2026, 2, 10, 0, 0, tzinfo=timezone.utc)
    steady = await add_counter_series(
        admin_client, test_db_pool, "10.9.3.1", start, [100 + 10.0 * i for i in range(9)])
    # +5, +5, reset to 0, then +5 per interval
    replaced = await add_counter_series(
        admin_client, test_db_pool, "10.9.3.2", start, [5000, 5005, 5010, 0, 5, 10, 15, 20, 25])
    try:
        result = await report(
            admin_client, [steady, replaced], start, start + timedelta(hours=2), granularity)
    finally:
        for meter in (steady, replaced):
            await admin_client.delete(f"/meters/{meter}")
    assert result["total_energy_kwh"] == pytest.approx(80 + 10 + 25)
