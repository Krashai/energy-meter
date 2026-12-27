"""Startup analysis on hand-made power curves (no database)."""

from datetime import datetime, timedelta, timezone

import pytest

from src.startup_analysis import Meter, QUARTER, analyze_startups, quarters, site_meters

START = datetime(2026, 11, 1, tzinfo=timezone.utc)
END = datetime(2026, 12, 1, tzinfo=timezone.utc)
MONDAYS = [datetime(2026, 11, d, 5, 0, tzinfo=timezone.utc) for d in (2, 9, 16, 23, 30)]


def curve(off, on, surge=(), since=timedelta(0), working=lambda q: True):
    """`off` at night and weekends; from each 05:00Z + `since` the surge, then `on` until 21:00Z."""
    series = {}
    for q in quarters(START - timedelta(hours=6), END + timedelta(hours=6)):
        began = q.replace(hour=5, minute=0) + since
        if q.weekday() >= 5 or not began <= q < q.replace(hour=21, minute=0) or not working(q):
            series[q] = off
            continue
        n = int((q - began) / QUARTER)
        series[q] = surge[n] if n < len(surge) and q.weekday() == 0 else on
    return series


def analyze(meters, power, restarts=MONDAYS):
    return analyze_startups(meters, power, restarts, START, END)


def test_site_is_the_chosen_meters_and_everything_below_them():
    meters = [Meter(1, "Grid"), Meter(2, "Main", None, 1), Meter(3, "Hall", None, 2),
              Meter(4, "Oven", None, 3), Meter(5, "Tenant", None, 1)]
    assert site_meters(meters, [2]) == [Meter(2, "Main"), meters[2], meters[3]]


def test_two_surges_at_once_make_the_peak_and_should_go_in_turn():
    meters = [Meter(1, "Main"), Meter(2, "Compressors", None, 1), Meter(3, "Oven", None, 1)]
    compressors = curve(10, 50, surge=(100, 100))
    oven = curve(0, 60, surge=(120, 120))
    main = {q: compressors[q] + oven[q] + 5 for q in oven}
    result = analyze(meters, {1: main, 2: compressors, 3: oven})

    assert result["verdict"] == "start_in_turn"
    assert result["other_peak"]["power_kw"] == 115
    startup = result["startups"][0]
    assert (startup["peak_time"], startup["peak_kw"]) == (MONDAYS[0], 225)
    assert startup["before_kw"] == 15 and startup["after_kw"] == 115
    # The loads add up to the plant, the unmetered rest included
    assert sum(m["at_peak_kw"] for m in startup["meters"]) == 225
    assert [(m["name"], m["rise_kw"]) for m in startup["meters"]] == [
        ("Oven", 120), ("Compressors", 90), ("Main", 0)]
    assert startup["meters"][0]["started_at"] == MONDAYS[0]
    assert startup["meters"][2]["is_remainder"] and startup["meters"][2]["started_at"] is None

    plan = result["plan"]
    assert plan["peak_before_kw"] == 225
    assert plan["peak_after_kw"] < 180
    assert plan["moves"] and all(m["name"] != "Main" for m in plan["moves"])
    assert max(p["planned_kw"] for s in result["startups"] for p in s["profile"]) == plan["peak_after_kw"]


def test_startup_below_another_peak_needs_no_change():
    busy = datetime(2026, 11, 12, 10, 0, tzinfo=timezone.utc)
    load = curve(0, 50, surge=(80,))
    load[busy] = 90
    result = analyze([Meter(1, "Oven")], {1: load})
    assert result["verdict"] == "not_the_peak"
    assert result["other_peak"] == {"time": busy, "power_kw": 90}
    assert result["plan"] is None
    assert not any(s["is_month_peak"] for s in result["startups"])


def test_a_level_that_stays_after_the_startup_cannot_be_spread():
    # Mondays run harder all day, so starting later only moves the same level
    a = curve(0, 50, surge=(80,) * 64)
    result = analyze([Meter(1, "A")], {1: a})
    # The rest of Monday is outside the startup and as high
    assert result["verdict"] == "not_the_peak"
    assert result["startups"][0]["after_kw"] == 80


def test_a_single_surge_cannot_be_lowered_by_delay():
    result = analyze([Meter(1, "Oven")], {1: curve(0, 50, surge=(80,))})
    assert result["verdict"] == "level_stays_high"
    assert result["plan"] is None


def test_plan_covers_every_startup_of_the_month():
    a, b = curve(0, 40, surge=(100,)), curve(0, 40, surge=(100,))
    # On the last Monday B started 15 minutes later on its own: moving A by 15 would collide with it
    last = MONDAYS[-1]
    b |= {last: 0, last + QUARTER: 100}
    result = analyze([Meter(1, "A"), Meter(2, "B")], {1: a, 2: b})
    planned = [p["planned_kw"] for s in result["startups"] for p in s["profile"]]
    assert len(result["startups"]) == 5
    assert max(planned) == result["plan"]["peak_after_kw"] == 140


def test_silent_main_meter_is_replaced_by_the_meters_below():
    meters = [Meter(1, "Main"), Meter(2, "Oven", None, 1)]
    oven = curve(0, 50, surge=(80,))
    main = {q: kw + 5 for q, kw in oven.items() if not MONDAYS[0] <= q < MONDAYS[0] + QUARTER}
    startup = analyze(meters, {1: main, 2: oven})["startups"][0]
    assert startup["peak_kw"] == 80
    assert startup["missing_meters"] == ["Main"]


def test_meter_without_any_readings_is_named():
    startup = analyze([Meter(1, "Oven"), Meter(2, "New")], {1: curve(0, 50)})["startups"][0]
    assert startup["missing_meters"] == ["New"]
    assert [m["name"] for m in startup["meters"]] == ["Oven"]


@pytest.mark.parametrize("restarts, power, verdict", [
    (MONDAYS, {}, "no_data"),
    ([], {1: curve(0, 50)}, "no_startups"),
    ([datetime(2026, 12, 7, 5, tzinfo=timezone.utc)], {1: curve(0, 50)}, "no_startups"),
])
def test_nothing_to_analyze(restarts, power, verdict):
    result = analyze([Meter(1, "Oven")], power, restarts)
    assert result["verdict"] == verdict
    assert result["startups"] == [] and result["plan"] is None


def test_meters_that_point_at_each_other_do_not_hang():
    result = analyze([Meter(1, "A", None, 2), Meter(2, "B", None, 1)], {1: curve(0, 5), 2: curve(0, 5)})
    assert result["verdict"] in ("no_data", "no_startups")


@pytest.mark.parametrize("sunday_kw, counted", [(5, True), (50, False)])
def test_after_production_only_a_plant_that_stopped_starts_up(sunday_kw, counted):
    load = curve(5, 50, surge=(80,))
    worked = MONDAYS[1]
    for q in quarters(worked - timedelta(hours=40), worked):
        load[q] = 50 if q < worked - timedelta(hours=30) else sunday_kw
    result = analyze_startups([Meter(1, "Oven")], {1: load}, MONDAYS, START, END, {worked})
    assert (worked in [s["restart"] for s in result["startups"]]) is counted
    # The surge of a real startup must not pass for a peak outside the startups
    assert result["verdict"] == ("level_stays_high" if counted else "not_the_peak")
