"""Monthly statement of the site: energy, peak against the contracted power, reactive energy, standstills."""

from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio

from src.billing import CounterReading, month_bounds, monthly_statement
from src.database.billing import BillingRepository
from src.database.standstill import Standstill
from src.standstill import StandstillSchedule

QUARTER = timedelta(minutes=15)
NOVEMBER = month_bounds("2026-11")
LATER = datetime(2027, 1, 15, tzinfo=timezone.utc)


def constant(kw: float, start=NOVEMBER[0], end=NOVEMBER[1], ind=0.0, cap=0.0, extra=None) -> list[CounterReading]:
    """Readings every 15 minutes at a constant power; `extra` adds kW in chosen quarters."""
    readings, a, i, c = [], 1000.0, 500.0, 50.0
    for q in range((end - start) // QUARTER + 1):
        readings.append(CounterReading(start + q * QUARTER, a, i, c))
        a += (kw + (extra or {}).get(q, 0)) / 4
        i += ind / 4
        c += cap / 4
    return readings


def statement(readings, limit=100.0, now=LATER, standstills=()) -> dict:
    return monthly_statement("2026-11", readings, limit, 0.5, now, standstills)


@pytest.mark.parametrize("month, hours", [
    ("2026-01", 744), ("2026-03", 743), ("2026-10", 745), ("2026-12", 744), ("2028-02", 696)])
def test_months_follow_the_polish_clock(month, hours):
    start, end = month_bounds(month)
    assert (end - start) / timedelta(hours=1) == hours
    assert start.hour == (22 if month == "2026-10" else 23)  # midnight in summer and in winter


def test_constant_load():
    s = statement({1: constant(40, ind=12, cap=2)})
    assert s["energy_kwh"] == pytest.approx(40 * 720)
    assert s["cost_pln"] == pytest.approx(40 * 720 * 0.5)
    assert s["peak_kw"] == pytest.approx(40)
    assert s["excess"] == {"quarters": 0, "max_kw": 0, "charged_kw": 0}
    assert (s["quarters"], s["incomplete_quarters"]) == (2880, 0)
    assert s["tg_phi"] == pytest.approx(0.3)
    assert s["inductive_excess_kvarh"] == 0
    assert s["capacitive_kvarh"] == pytest.approx(2 * 720)


def test_reactive_energy_above_the_free_limit():
    s = statement({1: constant(40, ind=20)})
    assert s["tg_phi"] == pytest.approx(0.5)
    assert s["inductive_excess_kvarh"] == pytest.approx((20 - 0.4 * 40) * 720)


def test_peak_is_the_highest_quarter_of_all_meters_together():
    # Each meter peaks at another time: the sum of their own peaks would be 60 + 70
    s = statement({1: constant(30, extra={10: 30}), 2: constant(40, extra={20: 30, 10: 5})})
    assert s["peak_kw"] == pytest.approx(105)
    assert s["peak_time"] == NOVEMBER[0] + 10 * QUARTER
    assert s["excess"]["max_kw"] == pytest.approx(5)


def test_one_excess_an_hour_and_the_ten_largest_are_charged():
    extra = {0: 70, 1: 60}  # the same hour: only 70 counts
    extra |= {4 * h: 50 + h for h in range(1, 13)}  # twelve more hours: 51..62 kW
    s = statement({1: constant(50, extra=extra)})
    assert s["excess"]["quarters"] == 14
    assert s["excess"]["max_kw"] == pytest.approx(20)
    assert s["excess"]["charged_kw"] == pytest.approx(20 + sum(range(4, 13)))


def test_without_contracted_power_there_is_no_excess():
    s = statement({1: constant(40)}, limit=None)
    assert s["excess"] is None and s["peak_kw"] == pytest.approx(40)


def test_energy_from_a_gap_at_the_turn_of_the_month_is_divided():
    readings = constant(40)
    del readings[1:8]  # 2 hours at the start: 1:45 missing
    before = CounterReading(NOVEMBER[0] - timedelta(hours=2), readings[0].active_kwh - 80, 0, 0)
    s = statement({1: [before] + readings[1:]})  # no reading at midnight either
    assert s["energy_kwh"] == pytest.approx(40 * 720)
    assert s["incomplete_quarters"] == 8


def test_replaced_meter_does_not_make_negative_energy():
    readings = constant(40)
    half = len(readings) // 2
    reset = [CounterReading(r.time, r.active_kwh - readings[half].active_kwh, 0, 0) for r in readings[half:]]
    s = statement({1: readings[:half] + reset})
    assert s["energy_kwh"] == pytest.approx(40 * 720 - 10)


def test_month_in_progress_ends_at_the_last_full_quarter():
    now = NOVEMBER[0] + timedelta(days=10, minutes=20)
    s = statement({1: constant(40, end=now)}, now=now)
    assert s["in_progress"] and s["quarters"] == 961 and s["incomplete_quarters"] == 0
    assert s["energy_kwh"] == pytest.approx(961 * 10)


@pytest.mark.parametrize("readings, now", [
    ({}, LATER), ({1: []}, LATER), ({1: constant(1)[:1]}, LATER),
    ({1: constant(1)}, NOVEMBER[0] - timedelta(days=3)), ({1: constant(1)}, NOVEMBER[0]),
])
def test_nothing_to_settle(readings, now):
    s = statement(readings, now=now)
    assert not s["has_data"]
    assert (s["energy_kwh"], s["peak_kw"], s["excess"], s["tg_phi"]) == (0, None, None, None)


def test_meter_without_readings_is_named_and_does_not_spoil_the_month():
    s = statement({1: constant(40, ind=10), 2: [], 3: constant(5, start=LATER, end=LATER + timedelta(days=1))})
    assert s["incomplete_quarters"] == 0 and s["tg_phi"] == pytest.approx(0.25)
    assert [m["energy_kwh"] for m in s["meters"]] == [pytest.approx(40 * 720), None, None]


def test_missing_reactive_counters_are_not_zero():
    readings = [CounterReading(r.time, r.active_kwh) for r in constant(40)]
    s = statement({1: readings, 2: constant(40, ind=10)})
    assert s["inductive_kvarh"] is None and s["tg_phi"] is None and s["inductive_excess_kvarh"] is None


def test_share_of_standstills_without_weekends_with_production():
    windows = StandstillSchedule().windows(*NOVEMBER)
    assert len(windows) == 5  # the first began in October, the last ends on 30 November
    standstills = [Standstill(w, "production" if n == 2 else "standstill", False) for n, w in enumerate(windows)]
    share = statement({1: constant(40)}, standstills=standstills)["standstill"]
    hours = 30 + 3 * 56  # the first weekend is cut at the start of the month
    assert (share["count"], share["production_count"]) == (4, 1)
    assert share["energy_kwh"] == pytest.approx(40 * hours)
    assert share["cost_pln"] == pytest.approx(20 * hours)
    assert share["share_pct"] == pytest.approx(100 * hours / 720, abs=0.05)


# --- With the database ---

@pytest_asyncio.fixture
async def plant(admin_client, test_db_pool):
    """Two main meters with a month of readings and one below, which must not be counted."""
    await test_db_pool.execute("DELETE FROM meters_config")
    now = datetime.now(timezone.utc)
    month = (now.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    start, end = month_bounds(month)
    ids = []
    for name, kw, parent in (("A", 40, None), ("B", 60, None), ("A1", 30, 0)):
        response = await admin_client.post("/meters", json={
            "name": name, "ip_address": f"10.21.0.{len(ids) + 1}", "contracted_power_kw": 100,
            "parent_meter_id": None if parent is None else ids[parent],
        })
        ids.append(response.json()["id"])
        await test_db_pool.executemany(
            """INSERT INTO measurements (time, meter_id, active_energy_import_kwh,
                   reactive_energy_ind_kvarh, reactive_energy_cap_kvarh) VALUES ($1, $2, $3, $4, $5)""",
            [(r.time, ids[-1], r.active_kwh, r.inductive_kvarh, r.capacitive_kvarh)
             for r in constant(kw, start - timedelta(hours=3), end + timedelta(hours=3), ind=kw / 4)])
    yield month, ids, (end - start) / timedelta(hours=1)
    await test_db_pool.execute("DELETE FROM meters_config")
    await test_db_pool.execute("DELETE FROM app_settings WHERE key LIKE 'site_%'")


async def test_statement_of_the_site(plant, admin_client):
    month, (a, b, _), hours = plant
    await admin_client.put("/settings", json={"energy_price_kwh": 0.85, "site_contracted_power_kw": 90})
    response = await admin_client.get("/reports/monthly", params={"month": month})
    assert response.status_code == 200, response.text
    s = response.json()
    assert s["energy_kwh"] == pytest.approx(100 * hours)
    assert s["cost_pln"] == pytest.approx(85 * hours)
    assert s["excess"] == {"quarters": hours * 4, "max_kw": 10, "charged_kw": 100}
    assert s["tg_phi"] == pytest.approx(0.25)
    assert s["incomplete_quarters"] == 0
    assert 20 < s["standstill"]["share_pct"] < 45
    assert s["meters"] == [
        {"meter_id": a, "name": "A", "energy_kwh": pytest.approx(40 * hours)},
        {"meter_id": b, "name": "B", "energy_kwh": pytest.approx(60 * hours)},
    ]


async def test_month_without_readings(plant, test_db_pool):
    s = await BillingRepository(test_db_pool).get_monthly_statement("2024-02")
    assert not s["has_data"] and s["energy_kwh"] == 0


@pytest.mark.parametrize("month", ["", "2026-13", "2026-1", "0000-01", "2026-11-01", "x", "2026-11\n"])
async def test_wrong_month_is_rejected(admin_client, month):
    assert (await admin_client.get("/reports/monthly", params={"month": month})).status_code == 422


async def test_statement_needs_a_login(api_client):
    api_client.headers.pop("Authorization", None)
    assert (await api_client.get("/reports/monthly", params={"month": "2026-11"})).status_code == 401
