"""GET /reports/startup on archived counters, with the standstills found in the same readings."""

from datetime import datetime, timedelta, timezone

import pytest

from src.database.standstill import StandstillRepository

QUARTER = timedelta(minutes=15)
# Polish time changes on 25 October 2026, so 6:00 is 04:00Z on the 19th and 05:00Z on the 26th
START = datetime(2026, 9, 30, 12, 0, tzinfo=timezone.utc)
END = datetime(2026, 11, 1, 6, 0, tzinfo=timezone.utc)


def polish_hours(q: datetime) -> tuple[int, float]:
    local = q + timedelta(hours=1 if q >= datetime(2026, 10, 25, 1, tzinfo=timezone.utc) else 2)
    return local.weekday(), local.hour + local.minute / 60


def power(q: datetime, surge: float) -> float:
    """5 kW in a standstill, 50 kW in production and the surge from 6:00 to 6:30 on Mondays."""
    weekday, hour = polish_hours(q)
    if weekday >= 5 or (weekday == 4 and hour >= 22) or (weekday == 0 and hour < 6):
        return 5
    return surge if weekday == 0 and hour < 6.5 else 50


async def add_meter(admin_client, pool, ip, surge, parent=None, skip=lambda q: False) -> int:
    response = await admin_client.post("/meters", json={
        "name": f"start-{ip}", "ip_address": ip, "contracted_power_kw": 200, "parent_meter_id": parent,
    })
    meter_id = response.json()["id"]
    counter, rows, q = 1000.0, [], START
    while q < END:
        counter += power(q, surge) / 4
        q += QUARTER  # the reading that closes the quarter
        if not skip(q):
            rows.append((q, meter_id, counter))
    await pool.executemany(
        "INSERT INTO measurements (time, meter_id, active_energy_import_kwh) VALUES ($1, $2, $3)", rows)
    return meter_id


@pytest.fixture
async def plant(admin_client, test_db_pool):
    # Other tests leave meters behind; only these may count as the plant
    await test_db_pool.execute("UPDATE meters_config SET is_active = FALSE")
    ids = [
        await add_meter(admin_client, test_db_pool, "10.9.30.1", 100),
        await add_meter(admin_client, test_db_pool, "10.9.30.2", 100),
    ]
    yield ids
    for meter_id in ids:
        await admin_client.delete(f"/meters/{meter_id}")


async def get(client, month):
    response = await client.get("/reports/startup", params={"month": month})
    assert response.status_code == 200, response.text
    return response.json()


async def test_startup_that_makes_the_peak(admin_client, plant):
    report = await get(admin_client, "2026-10")
    assert report["verdict"] == "start_in_turn"
    assert report["other_peak"]["power_kw"] == pytest.approx(100)
    restarts = [datetime.fromisoformat(s["restart"]) for s in report["startups"]]
    # 6:00 in Poland on both sides of the time change
    assert restarts == [datetime(2026, 10, d, h, tzinfo=timezone.utc)
                        for d, h in ((5, 4), (12, 4), (19, 4), (26, 5))]
    for s in report["startups"]:
        assert s["peak_kw"] == pytest.approx(200)
        assert sum(m["at_peak_kw"] for m in s["meters"]) == pytest.approx(200)
        assert s["missing_meters"] == []
    assert [m["delay_minutes"] for m in report["plan"]["moves"]] == [30]
    # One surge beside the other meter's 50 kW, and never both at once
    assert report["plan"]["peak_after_kw"] == pytest.approx(150)


async def test_site_meters_from_the_settings_give_the_peak_of_the_monthly_statement(admin_client, plant):
    response = await admin_client.put("/settings", json={"site_meter_ids": [plant[0]]})
    assert response.status_code == 204
    try:
        report = await get(admin_client, "2026-10")
        statement = (await admin_client.get("/reports/monthly", params={"month": "2026-10"})).json()
    finally:
        await admin_client.put("/settings", json={"site_meter_ids": []})
    highest = max(s["peak_kw"] for s in report["startups"])
    assert highest == pytest.approx(100)
    assert statement["peak_kw"] == pytest.approx(highest, abs=0.1)
    assert {m["meter_id"] for s in report["startups"] for m in s["meters"]} == {plant[0]}


async def test_weekend_worked_through_has_no_startup(admin_client, test_db_pool, plant):
    # From Friday 16 October 22:00 until Monday 6:00 both meters keep drawing 50 kW, not 5
    since, until = datetime(2026, 10, 16, 20, tzinfo=timezone.utc), datetime(2026, 10, 19, 4, tzinfo=timezone.utc)
    await test_db_pool.execute("""
        UPDATE measurements SET active_energy_import_kwh = active_energy_import_kwh
            + 45 * EXTRACT(EPOCH FROM LEAST(time, $3) - $2) / 3600
        WHERE meter_id = ANY($1::int[]) AND time > $2""", plant, since, until)
    report = await get(admin_client, "2026-10")
    assert [s["restart"][:10] for s in report["startups"]] == ["2026-10-05", "2026-10-12", "2026-10-26"]


async def test_saturday_shift_leaves_the_monday_startup(admin_client, test_db_pool, plant):
    standstills = StandstillRepository(test_db_pool)
    await standstills.mark_week("2026-W42", "production")  # Friday 16 October, at rest on Sunday
    try:
        report = await get(admin_client, "2026-10")
    finally:
        await standstills.mark_week("2026-W42", None)
    assert len(report["startups"]) == 4
    assert report["verdict"] == "start_in_turn"


async def test_month_without_readings(admin_client, plant):
    report = await get(admin_client, "2026-03")
    assert (report["verdict"], report["startups"], report["plan"]) == ("no_data", [], None)


async def test_outage_does_not_become_a_peak(admin_client, test_db_pool, plant):
    # Two days of silence end on a Wednesday: the counter then jumps by 48 hours of energy
    since, until = (datetime(2026, 10, d, 9, tzinfo=timezone.utc) for d in (13, 15))
    await test_db_pool.execute(
        "DELETE FROM measurements WHERE meter_id = $1 AND time > $2 AND time < $3", plant[0], since, until)
    report = await get(admin_client, "2026-10")
    assert report["other_peak"]["power_kw"] == pytest.approx(100)


@pytest.mark.parametrize("month", ["", "2026-13", "2026-1", "1999-01", "2026-10-01", "październik"])
async def test_wrong_month_is_rejected(admin_client, month):
    assert (await admin_client.get("/reports/startup", params={"month": month})).status_code == 422


async def test_requires_login(api_client):
    api_client.headers.pop("Authorization", None)
    assert (await api_client.get("/reports/startup", params={"month": "2026-10"})).status_code == 401
