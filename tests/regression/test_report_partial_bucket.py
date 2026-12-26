"""Energy used before the first full bucket was dropped, so the same period cost
less in a daily report than in a 15-minute one (always, for local-time days in Poland)."""

from datetime import datetime, timedelta, timezone

import pytest

from ._report_data import add_counter_series, report


@pytest.mark.parametrize("granularity", ["15m", "1h", "1d", "1w"])
async def test_total_does_not_depend_on_granularity(admin_client, test_db_pool, granularity):
    # 1 kWh every 15 min from 21:00Z; the period is one Polish winter day (23:00Z-23:00Z)
    start = datetime(2026, 1, 14, 21, 0, tzinfo=timezone.utc)
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.2.1", start, list(range(200)))
    date_from = datetime(2026, 1, 14, 23, 0, tzinfo=timezone.utc)
    try:
        result = await report(admin_client, [meter], date_from, date_from + timedelta(days=1), granularity)
    finally:
        await admin_client.delete(f"/meters/{meter}")
    # 96 quarters in a day; the reading taken at 23:00 sharp belongs to the day before
    assert result["total_energy_kwh"] == pytest.approx(96.0)
    assert sum(p["active_energy_kwh"] for p in result["data"]) == pytest.approx(96.0)
