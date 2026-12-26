"""The CSV gave the period in the time zone of the request and the rows in UTC, and named
neither."""

from datetime import datetime, timezone

from ._report_data import add_counter_series


async def test_csv_period_and_rows_use_the_same_named_zone(admin_client, test_db_pool):
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.16.1",
                                     datetime(2026, 1, 14, 23, 0, tzinfo=timezone.utc), [0.0, 1.0])
    try:
        response = await admin_client.post("/reports/export", json={
            "meter_ids": [meter], "date_from": "2026-01-15T00:00:00+01:00",
            "date_to": "2026-01-16T00:00:00+01:00", "granularity": "15m"})
    finally:
        await admin_client.delete(f"/meters/{meter}")
    text = response.content.decode("utf-8-sig")
    assert "Okres od (UTC):;2026-01-14 23:00" in text
    assert "Okres do (UTC):;2026-01-15 23:00" in text
    assert "Data i godzina (UTC);" in text and "\n2026-01-14 23:00;" in text
