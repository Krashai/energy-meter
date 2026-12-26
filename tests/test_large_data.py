"""Reports over the largest period the API accepts."""

import csv
import io
import time
from datetime import datetime, timedelta, timezone

import pytest

METERS = 10
DAYS = 366


async def test_year_long_report_and_export(admin_client, test_db_pool):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    ids = []
    for n in range(METERS):
        r = await admin_client.post("/meters", json={
            "name": f"big-{n}", "ip_address": f"10.8.0.{n + 1}", "contracted_power_kw": 100})
        ids.append(r.json()["id"])
    try:
        # 1 kWh per meter every 15 minutes: over 350 000 rows
        await test_db_pool.execute(
            "INSERT INTO measurements (time, meter_id, active_energy_import_kwh) "
            "SELECT $1::timestamptz + n * INTERVAL '15 minutes', m, n "
            "FROM generate_series(0, $2::int) n, unnest($3::int[]) m", start, DAYS * 96, ids)
        request = {"meter_ids": ids, "date_from": start.isoformat(),
                   "date_to": (start + timedelta(days=DAYS)).isoformat(), "granularity": "15m"}
        began = time.monotonic()
        report = await admin_client.post("/reports/generate", json=request)
        export = await admin_client.post("/reports/export", json=request)
        elapsed = time.monotonic() - began
    finally:
        for meter_id in ids:
            await admin_client.delete(f"/meters/{meter_id}")

    assert report.status_code == 200
    assert report.json()["total_energy_kwh"] == pytest.approx(METERS * DAYS * 96)
    assert export.status_code == 200
    rows = list(csv.reader(io.StringIO(export.content.decode("utf-8-sig")), delimiter=";"))
    header = next(i for i, row in enumerate(rows) if row and row[0] == "Data i godzina (UTC)")
    assert len(rows) - header - 1 == DAYS * 96
    assert elapsed < 30, f"took {elapsed:.1f} s; nginx gives up after 60 s"
