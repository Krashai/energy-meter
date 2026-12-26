"""The Grafana energy panel was always 0 (max - min of a bucket that holds one reading), and
the daily view missed the first quarter of every day."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from ._report_data import add_counter_series

ROOT = Path(__file__).resolve().parents[2]
DAY = datetime(2026, 5, 10, tzinfo=timezone.utc)


def energy_panel_query() -> str:
    dashboard = (ROOT / "grafana/provisioning/dashboards/meter_technical_analysis.json").read_text()

    def queries(node):
        if isinstance(node, dict):
            if "Energia (kWh)" in str(node.get("rawSql", "")):
                yield node["rawSql"]
            node = list(node.values())
        if isinstance(node, list):
            for child in node:
                yield from queries(child)

    return next(queries(json.loads(dashboard)))


async def test_energy_panel_shows_the_consumption(admin_client, test_db_pool):
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.17.1", DAY,
                                     [25.0 * i for i in range(9)])
    start, end = (f"'{t.isoformat()}'" for t in (DAY + timedelta(hours=1), DAY + timedelta(hours=2)))
    sql = (energy_panel_query().replace("${meter}", str(meter))
           .replace("$__timeFilter(start)", f"start BETWEEN {start} AND {end}")
           .replace("$__timeFrom()", start).replace("$__timeTo()", end))
    try:
        rows = await test_db_pool.fetch(sql)
    finally:
        await admin_client.delete(f"/meters/{meter}")
    assert [r["Energia (kWh)"] for r in rows] == [25.0] * 4
    assert rows[0]["time"] == DAY + timedelta(hours=1)


@pytest.mark.parametrize("migrated", [False, True])
async def test_daily_view_counts_whole_days(admin_client, test_db_pool, migrated):
    if migrated:  # an existing database gets the same view as a new one
        definition = "SELECT pg_get_viewdef('v_daily_energy_cost'::regclass)"
        new = await test_db_pool.fetchval(definition)
        await test_db_pool.execute(
            (ROOT / "db/migrations/002_daily_energy_view.sql").read_text())
        assert await test_db_pool.fetchval(definition) == new
    meter = await add_counter_series(admin_client, test_db_pool, "10.9.17.2", DAY,
                                     [10.0 * i for i in range(193)])
    try:
        rows = await test_db_pool.fetch("SELECT day, energy_kwh, estimated_cost_pln, reactive_ind_kvarh "
                                        "FROM v_daily_energy_cost WHERE name = 'rep-10.9.17.2'")
    finally:
        await admin_client.delete(f"/meters/{meter}")
    assert [(float(r["energy_kwh"]), float(r["estimated_cost_pln"])) for r in rows] == [(960, 816)] * 2
    assert rows[0]["reactive_ind_kvarh"] is None
