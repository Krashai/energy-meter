"""The standstill report: comparison with earlier weekends, production left out."""

from datetime import date, datetime, timedelta, timezone

import pytest

from src.standstill import PLANT_TZ, StandstillSchedule

from ._standstill_data import add_meter, add_power, plant_power, remove

URL = "/reports/standstill"
LAST = StandstillSchedule().last_completed(datetime.now(timezone.utc))
WEEK = timedelta(weeks=1)
BEGIN = StandstillSchedule().in_week_of(LAST.day - 6 * WEEK).start - timedelta(days=4)
END = LAST.end + timedelta(minutes=15)


async def get(client, **params) -> dict:
    response = await client.get(URL, params=params)
    assert response.status_code == 200, response.text
    return response.json()



@pytest.fixture
async def plant(admin_client, test_db_pool):
    """
    Main meter 40 kW at rest over a compressor (11 kW), ventilation (12 kW) and packing (0 kW).
    The last weekend the compressor takes 18 kW and packing 4 kW more. A Saturday shift three
    weeks before.
    """
    shift_day = LAST.day - 3 * WEEK + timedelta(days=1)

    def shift(t):
        return t.date() == shift_day and 6 <= t.hour < 14

    def in_last(t):
        return LAST.contains(t.astimezone(timezone.utc))

    main = await add_meter(admin_client, "Główny", "10.21.0.1")
    compressor = await add_meter(admin_client, "Sprężarkownia", "10.21.0.2", main)
    ventilation = await add_meter(admin_client, "Wentylacja", "10.21.0.3", main)
    packing = await add_meter(admin_client, "Pakowanie", "10.21.0.4", main)
    for meter, power in {
        main: lambda t: 300 if shift(t) else plant_power(t, 51 if in_last(t) else 40),
        compressor: lambda t: 60 if shift(t) else plant_power(t, 18 if in_last(t) else 11, 60),
        ventilation: lambda t: 12,
        packing: lambda t: 50 if shift(t) else plant_power(t, 4 if in_last(t) else 0, 50),
    }.items():
        await add_power(test_db_pool, meter, BEGIN, END, power)
    yield {"main": main, "compressor": compressor, "ventilation": ventilation, "packing": packing}
    await remove(test_db_pool)


async def test_report_finds_what_was_left_on(admin_client, plant):
    price = (await admin_client.get("/settings")).json()["energy_price_kwh"]
    report = await get(admin_client)

    assert report["weekend"]["date"] == LAST.day.isoformat()
    assert (report["weekend"]["kind"], report["newer"]) == ("standstill", None)
    total = report["plant"]
    assert total["avg_kw"] == pytest.approx(51)
    assert total["kwh"] == pytest.approx(51 * LAST.hours)
    assert total["cost"] == pytest.approx(51 * LAST.hours * price, abs=0.01)
    assert (total["typical_kw"], total["diff_kw"], total["status"]) == (40, 11, "higher")
    assert total["diff_cost"] == pytest.approx(11 * LAST.hours * price, abs=0.01)
    assert report["main_meters"] == ["Główny"]

    found = {m["id"]: (m["avg_kw"], m["typical_kw"], m["status"]) for m in report["meters"]}
    assert found == {
        plant["main"]: (51, 40, "higher"), plant["compressor"]: (18, 11, "higher"),
        plant["ventilation"]: (12, 12, "usual"), plant["packing"]: (4, 0, "higher"),
    }
    assert [m["has_submeters"] for m in report["meters"] if m["id"] == plant["main"]] == [True]
    assert {(h["kw"], h["typical_kw"]) for h in report["hourly"]} == {(51, 40)}


async def test_production_weekend_is_shown_but_not_compared(admin_client, plant):
    shifted = (LAST.day - 3 * WEEK).isoformat()
    report = await get(admin_client)
    assert [w["date"] for w in report["history"] if w["kind"] == "production"] == [shifted]
    assert report["compared"] == 5

    report = await get(admin_client, weekend=shifted)
    assert report["weekend"]["kind"] == "production"
    assert report["plant"]["avg_kw"] > 70
    assert report["plant"]["status"] == "unknown"
    assert {m["status"] for m in report["meters"]} == {"unknown"}
    assert report["newer"] == (LAST.day - 2 * WEEK).isoformat()


async def test_mark_changes_the_comparison_and_can_be_undone(admin_client, plant):
    async def mark(kind):
        response = await admin_client.put(f"{URL}/weekends/{LAST.day - WEEK}", json={"kind": kind})
        assert response.status_code == 204, response.text
        return await get(admin_client)

    report = await mark("production")
    assert report["compared"] == 4
    assert (report["history"][-2]["kind"], report["history"][-2]["marked"]) == ("production", True)
    report = await mark(None)
    assert (report["compared"], report["history"][-2]["marked"]) == (5, False)


async def test_changed_hours_change_the_report(admin_client, plant):
    hours = {"start_weekday": 5, "start_time": "14:00", "end_weekday": 6, "end_time": "22:00"}
    assert (await admin_client.put(f"{URL}/schedule", json=hours)).status_code == 204
    report = await get(admin_client)
    assert report["schedule"] == hours
    start = datetime.fromisoformat(report["weekend"]["start"]).astimezone(PLANT_TZ)
    assert (start.weekday(), start.hour) == (5, 14)
    assert len(report["hourly"]) == 32


async def test_missing_main_meter_is_named_and_not_taken_for_a_saving(admin_client, test_db_pool, plant):
    other = await add_meter(admin_client, "Stacja B", "10.21.0.5")
    await add_power(test_db_pool, other, BEGIN, LAST.start + timedelta(hours=9), lambda t: 100)
    report = await get(admin_client)
    assert (report["main_meters"], report["missing_meters"]) == (["Główny"], ["Stacja B"])
    assert (report["plant"]["avg_kw"], report["plant"]["typical_kw"]) == (51, 40)
    row = next(m for m in report["meters"] if m["id"] == other)
    assert (row["complete"], row["kwh"], row["status"]) == (False, 900, "unknown")


async def test_without_data_the_report_is_empty(admin_client, test_db_pool):
    assert (await get(admin_client))["meters"] == []
    try:
        await add_meter(admin_client, "new", "10.21.0.9")
        report = await get(admin_client)
        assert (report["older"], report["compared"], report["missing_meters"]) == (None, 0, ["new"])
        assert report["plant"]["kwh"] is None
        assert all(h["kw"] is None for h in report["hourly"])
    finally:
        await remove(test_db_pool)


@pytest.mark.parametrize("weekend", ["9999-12-31", "0001-01-01", "x", (LAST.day + WEEK).isoformat()])
async def test_weekend_that_has_not_ended_is_refused(admin_client, weekend):
    assert (await admin_client.get(URL, params={"weekend": weekend})).status_code == 422
    assert (await admin_client.put(f"{URL}/weekends/{weekend}", json={"kind": None})).status_code == 422


@pytest.mark.parametrize("change", [
    {"start_weekday": 7}, {"start_time": "24:00"}, {"start_time": "6:00"}, {"end_time": "22:00", "end_weekday": 4},
])
async def test_wrong_hours_are_refused(admin_client, change):
    hours = {"start_weekday": 4, "start_time": "22:00", "end_weekday": 0, "end_time": "06:00"}
    assert (await admin_client.put(f"{URL}/schedule", json=hours | change)).status_code == 422


async def test_report_needs_a_login(api_client):
    api_client.headers.pop("Authorization", None)
    assert (await api_client.get(URL)).status_code == 401
    assert (await api_client.put(f"{URL}/schedule", json={})).status_code == 401
