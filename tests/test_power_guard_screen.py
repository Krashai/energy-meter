"""Power Guard screen: src/web/power_guard.py and scripts/forecast_accuracy.py."""

from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio

from src.database.repository import MeasurementRepository
from src.loops.power_guard import get_billing_window_start
from src.web.power_guard import Target, build_live, energy_until
from tests.regression._scripts import run_script

# A finished quarter, so that the tests do not depend on the minute they run in
START = get_billing_window_start() - timedelta(hours=2)
TEN = START + timedelta(minutes=10)


@pytest_asyncio.fixture
async def plant(admin_client, test_db_pool):
    """Creates meters and removes them with their readings."""
    ids = []

    async def add(name: str, limit: float = 500, parent: int | None = None) -> int:
        r = await admin_client.post("/meters", json={
            "name": name, "ip_address": f"10.9.77.{len(ids) + 1}",
            "contracted_power_kw": limit, "parent_meter_id": parent})
        assert r.status_code == 201, r.text
        ids.append(r.json()["id"])
        return ids[-1]

    yield add
    for id_ in ids:
        await admin_client.delete(f"/meters/{id_}")


async def add_readings(pool, meter_id, start, end, kw):
    """kw: a number, or a function of the time."""
    rows = []
    while start <= end:
        rows.append((start, meter_id, float(kw(start) if callable(kw) else kw)))
        start += timedelta(seconds=20)
    await pool.executemany(
        "INSERT INTO power_readings (time, meter_id, active_power_kw) VALUES ($1, $2, $3)", rows)


async def add_counters(pool, meter_id, start, averages, first=1000.0):
    """Counter readings that give the wanted average power in the following quarters."""
    rows, kwh = [(start, meter_id, first)], first
    for i, kw in enumerate(averages, 1):
        kwh += kw / 4
        rows.append((start + timedelta(minutes=15 * i), meter_id, kwh))
    await pool.executemany(
        "INSERT INTO measurements (time, meter_id, active_energy_import_kwh) VALUES ($1, $2, $3)", rows)


def one(meter_id, limit=500.0):
    return Target(name="x", meter_ids=[meter_id], limit_kw=limit)


async def test_forecast_and_the_power_to_shed(plant, test_db_pool):
    """The example given to the user: 480 kW on average, 560 kW now, limit 500 kW."""
    meter = await plant("shed")
    jump = START + timedelta(minutes=5)
    await add_readings(test_db_pool, meter, START, TEN, lambda t: 560 if t >= jump else 400)
    live = await build_live(test_db_pool, one(meter), TEN)
    assert live.seconds_remaining == 300
    assert live.current_kw == 560
    assert live.forecast_kw == pytest.approx(507, abs=2)
    assert live.allowed_kw == pytest.approx(540, abs=6)
    assert live.shed_kw == pytest.approx(20, abs=6)
    assert live.level == "CRITICAL" and not live.limit_used_up and not live.incomplete
    kw = [p.kw for p in live.trajectory]
    assert kw == sorted(kw) and live.trajectory[-1].seconds == 600
    # The end of the solid line plus the rest at the present power is the forecast
    assert kw[-1] + 560 * 300 / 900 == pytest.approx(live.forecast_kw, abs=0.2)


async def test_energy_equals_the_one_used_by_the_alarms(plant, test_db_pool):
    meter = await plant("same")
    now = datetime.now(timezone.utc)
    start = now - timedelta(minutes=9)
    await add_readings(test_db_pool, meter, start + timedelta(seconds=13), now,
                       lambda t: 100 + t.minute * 7 % 50)
    repo = MeasurementRepository(test_db_pool)
    readings = [(r.timestamp, r.active_power_kw)
                for r in await repo.get_power_readings_in_window(meter, start, now)]
    alarm = await repo.calculate_energy_in_window(meter, start)
    assert energy_until(readings, start, now, now) == pytest.approx(alarm, rel=0.01)


async def test_nothing_helps_once_the_energy_is_used_up(plant, test_db_pool):
    meter = await plant("late")
    await add_readings(test_db_pool, meter, START, TEN, 800)
    live = await build_live(test_db_pool, one(meter), TEN)
    assert live.limit_used_up and live.allowed_kw is None and live.shed_kw is None


async def test_first_seconds_of_a_quarter_use_the_previous_reading(plant, test_db_pool):
    meter = await plant("early")
    await add_readings(test_db_pool, meter, START - timedelta(minutes=3), START - timedelta(seconds=5), 300)
    live = await build_live(test_db_pool, one(meter), START + timedelta(seconds=8))
    assert live.forecast_kw == pytest.approx(300, abs=1)


async def test_silent_meter_gives_no_forecast(plant, test_db_pool):
    good, silent = await plant("good"), await plant("silent")
    await add_readings(test_db_pool, good, START, TEN, 300)
    await add_readings(test_db_pool, silent, START, TEN - timedelta(minutes=3), 300)
    live = await build_live(
        test_db_pool, Target(name="site", meter_ids=[good, silent], limit_kw=500), TEN)
    assert live.silent_meters == ["silent"]
    assert live.forecast_kw is None and live.level is None and live.trajectory == []


async def test_gap_in_the_quarter_is_reported(plant, test_db_pool):
    meter = await plant("gap")
    await add_readings(test_db_pool, meter, START + timedelta(minutes=6), TEN, 300)
    assert (await build_live(test_db_pool, one(meter), TEN)).incomplete


async def test_several_meters_are_added_up(plant, test_db_pool):
    a, b = await plant("a"), await plant("b")
    await add_readings(test_db_pool, a, START, TEN, 200)
    await add_readings(test_db_pool, b, START, TEN, 100)
    target = Target(name="site", meter_ids=[a, b], limit_kw=None)
    live = await build_live(test_db_pool, target, TEN)
    assert live.current_kw == 300 and live.forecast_kw == pytest.approx(300, abs=1)
    assert live.limit_kw is None and live.level is None and live.allowed_kw is None


async def test_rising_loads_name_the_source_and_not_the_board(plant, test_db_pool):
    root = await plant("root")
    board = await plant("board", parent=root)
    press, fan = await plant("press", parent=board), await plant("fan", parent=board)
    jump = TEN - timedelta(minutes=2)
    # The press takes 60 kW more, something without a meter on the main board 30 kW more
    for meter, before, after in ((root, 200, 290), (board, 100, 160), (press, 40, 100), (fan, 60, 60)):
        await add_readings(test_db_pool, meter, START, TEN,
                           lambda t, b=before, a=after: a if t > jump else b)
    live = await build_live(test_db_pool, one(root), TEN)
    assert [(r.name, r.rise_kw, r.unmetered) for r in live.rising] == [
        ("press", 60, False), ("root", 30, True)]
    assert live.has_submeters and live.rising[0].current_kw == 100
    alone = await build_live(test_db_pool, one(press), TEN)
    assert not alone.has_submeters and alone.rising == []


def period(start, quarters):
    return {"date_from": start.isoformat(),
            "date_to": (start + timedelta(minutes=15 * quarters)).isoformat()}


async def test_history_lists_the_quarters_over_the_limit(admin_client, plant, test_db_pool):
    meter = await plant("hist")
    await add_counters(test_db_pool, meter, START, [490, 500, 520, 510])
    r = await admin_client.get("/power-guard/history", params={"meter_id": meter, **period(START, 4)})
    body = r.json()
    assert r.status_code == 200, r.text
    assert (body["quarters"], body["missing_quarters"], body["peak_kw"]) == (4, 0, 520)
    assert datetime.fromisoformat(body["peak_start"]) == START + timedelta(minutes=30)
    assert [(q["avg_kw"], q["excess_kw"]) for q in body["over_limit"]] == [(510, 10), (520, 20)]


async def test_history_does_not_spread_an_outage_over_one_quarter(admin_client, plant, test_db_pool):
    meter = await plant("outage")
    await add_counters(test_db_pool, meter, START, [400, 400, 400, 400])
    await test_db_pool.execute("DELETE FROM measurements WHERE meter_id = $1 AND time = $2",
                               meter, START + timedelta(minutes=30))
    # A reading taken by hand must not split a quarter
    await test_db_pool.execute("INSERT INTO measurements (time, meter_id, active_energy_import_kwh) "
                               "VALUES ($1, $2, 1050)", START + timedelta(minutes=7), meter)
    body = (await admin_client.get(
        "/power-guard/history", params={"meter_id": meter, **period(START, 4)})).json()
    assert (body["quarters"], body["missing_quarters"]) == (2, 2)
    assert body["over_limit"] == [] and body["peak_kw"] == 400


async def test_connection_adds_its_meters_and_uses_the_contracted_power(admin_client, plant, test_db_pool):
    a, b = await plant("tr-a"), await plant("tr-b")
    now = datetime.now(timezone.utc)
    for meter, kw in ((a, 200), (b, 100)):
        await add_readings(test_db_pool, meter, now - timedelta(minutes=16), now, kw)
        await add_counters(test_db_pool, meter, START, [kw, kw])
    site = {"site_meter_ids": [a, b], "site_contracted_power_kw": 280}
    try:
        assert (await admin_client.put("/settings", json=site)).status_code == 204
        live = (await admin_client.get("/power-guard/live")).json()
        history = (await admin_client.get("/power-guard/history", params=period(START, 2))).json()
        await admin_client.put("/settings", json={"site_contracted_power_kw": None})
        no_limit = (await admin_client.get("/power-guard/live")).json()
    finally:
        await admin_client.put("/settings", json={"site_meter_ids": [], "site_contracted_power_kw": None})
    assert (live["measured_by"], live["limit_kw"], live["level"]) == (["tr-a", "tr-b"], 280, "CRITICAL")
    assert live["forecast_kw"] == pytest.approx(300, abs=1)
    assert [q["excess_kw"] for q in history["over_limit"]] == [20, 20]
    assert no_limit["limit_kw"] is None and no_limit["forecast_kw"] and no_limit["level"] is None


async def test_requests_that_make_no_sense(admin_client, plant):
    meter = await plant("bad")
    now = datetime.now(timezone.utc)
    history = "/power-guard/history"
    assert (await admin_client.get("/power-guard/live", params={"meter_id": 999999})).status_code == 404
    assert (await admin_client.get("/power-guard/live", params={"meter_id": 2**40})).status_code == 422
    for bad in ({}, {"date_from": "2026-01-01T00:00:00", "date_to": "2026-02-01T00:00:00"},
                period(now, 0), period(now, -4), period(now, 4 * 24 * 400)):
        assert (await admin_client.get(history, params={"meter_id": meter, **bad})).status_code == 422, bad
    live = (await admin_client.get("/power-guard/live", params={"meter_id": meter})).json()
    assert live["silent_meters"] == ["bad"] and live["forecast_kw"] is None
    assert (await admin_client.get("/power-guard/live", params={"meter_id": 999999},
                                   headers={"Authorization": "Bearer x"})).status_code == 401


async def test_accuracy_script_only_reads_and_finds_the_error(plant, test_db_pool):
    steady, jumpy = await plant("steady"), await plant("jumpy", limit=100)
    day = START - timedelta(days=1)
    end = day + timedelta(minutes=30)
    await add_readings(test_db_pool, steady, day, end, 300)
    await add_counters(test_db_pool, steady, day, [300, 300])
    # 80 kW, and 140 kW from the 9th minute: 104 kW on average, foreseen only after the change
    await add_readings(test_db_pool, jumpy, day, end,
                       lambda t: 140 if (t - day).total_seconds() % 900 >= 540 else 80)
    await add_counters(test_db_pool, jumpy, day, [104, 104])
    count = "SELECT (SELECT COUNT(*) FROM power_readings), (SELECT COUNT(*) FROM measurements)"
    before = await test_db_pool.fetchrow(count)
    code, output = await run_script(test_db_pool, "scripts/forecast_accuracy.py", str(steady), str(jumpy))
    assert code == 0, output
    assert await test_db_pool.fetchrow(count) == before
    second, first = output.split("\nsteady ")  # in the order of the names
    assert "0,0 kW (0,0%)" in first and "Przekroczenia mocy umownej: 0" in first
    assert "w  5. minucie: przewidziane 0 z 2" in second
    assert "w 10. minucie: przewidziane 2 z 2" in second
    assert "24,0 kW (24,0%)" in second


async def test_accuracy_script_rejects_unknown_meters(test_db_pool):
    code, output = await run_script(test_db_pool, "scripts/forecast_accuracy.py", "999999")
    assert code == 1 and "Nie ma takich liczników" in output


async def test_accuracy_script_says_what_is_missing(plant, test_db_pool):
    day = (datetime.now(timezone.utc) - timedelta(days=2)).replace(
        hour=10, minute=0, second=0, microsecond=0)
    no_readings, gaps = await plant("a-no-readings"), await plant("b-gaps")
    for meter in (no_readings, gaps):
        await add_counters(test_db_pool, meter, day, [80, 80])
    await add_readings(test_db_pool, gaps, day, day + timedelta(minutes=5), 80)
    code, output = await run_script(
        test_db_pool, "scripts/forecast_accuracy.py", str(no_readings), str(gaps))
    assert code == 0, output
    first, second = output.split("\nb-gaps ")
    assert "kwadransów z licznika energii 2, odczytów mocy 0." in first
    assert "kwadransów z licznika energii 2, odczytów mocy 16." in second
