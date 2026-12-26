"""When the plant stands still and which weekends had production."""

from datetime import date, datetime, time, timedelta, timezone

import pytest

from src.database.standstill import StandstillRepository
from src.standstill import PLANT_TZ, StandstillSchedule, weeks_with_production

from ._standstill_data import add_meter, add_power, hourly, plant_power, remove

UTC = timezone.utc
SCHEDULE = StandstillSchedule()
START, END = datetime(2026, 9, 7, tzinfo=UTC), datetime(2026, 10, 19, 12, tzinfo=UTC)


def saturday_shift(day: date, first_hour: int = 6, last_hour: int = 14):
    def power(local: datetime) -> float:
        if local.date() == day and first_hour <= local.hour < last_hour:
            return 250
        return plant_power(local)
    return power


# --- Hours ---

def test_default_standstill_lasts_from_friday_evening_to_monday_morning():
    window = SCHEDULE.in_week_of(date(2026, 12, 16))
    assert window.start == datetime(2026, 12, 18, 21, 0, tzinfo=UTC)
    assert window.end == datetime(2026, 12, 21, 5, 0, tzinfo=UTC)
    assert (window.day, window.week, window.hours) == (date(2026, 12, 18), "2026-W51", 56)


@pytest.mark.parametrize("friday, hours", [(date(2026, 3, 27), 55), (date(2026, 10, 23), 57)])
def test_clock_change_keeps_local_hours(friday, hours):
    window = SCHEDULE.in_week_of(friday)
    assert window.hours == hours
    assert window.end.astimezone(PLANT_TZ).time() == time(6, 0)


def test_last_completed_does_not_include_a_standstill_in_progress():
    monday = datetime(2026, 12, 21, 5, 0, tzinfo=UTC)
    assert SCHEDULE.last_completed(monday).day == date(2026, 12, 18)
    assert SCHEDULE.last_completed(monday - timedelta(seconds=1)).day == date(2026, 12, 11)


def test_windows_include_those_cut_by_the_edges_of_the_period():
    found = SCHEDULE.windows(datetime(2026, 12, 19, tzinfo=UTC), datetime(2026, 12, 26, tzinfo=UTC))
    assert [w.day for w in found] == [date(2026, 12, 18), date(2026, 12, 25)]
    assert SCHEDULE.windows(found[0].end, found[1].start) == []


def test_standstill_can_start_on_saturday_and_end_on_sunday():
    window = StandstillSchedule(5, time(14, 0), 6, time(22, 0)).in_week_of(date(2026, 12, 21))
    assert (window.day, window.hours) == (date(2026, 12, 26), 32)


@pytest.mark.parametrize("schedule", [
    (4, time(22, 0), 4, time(22, 0)), (4, time(22, 0), 4, time(22, 30)), (0, time(6, 0), 0, time(5, 0)),
])
def test_impossible_hours_are_refused(schedule):
    with pytest.raises(ValueError):
        StandstillSchedule(*schedule)


# --- Production ---

def recognised(power) -> set[str]:
    return weeks_with_production(SCHEDULE.windows(START, END), hourly(START, END, power))


def test_saturday_shift_is_production():
    assert recognised(saturday_shift(date(2026, 9, 26))) == {"2026-W39"}


def test_quiet_weekends_and_a_forgotten_machine_are_not_production():
    assert recognised(plant_power) == set()
    assert recognised(lambda t: plant_power(t) + (60 if t.date() == date(2026, 9, 26) else 0)) == set()


def test_work_that_ends_late_on_friday_is_not_production():
    assert recognised(saturday_shift(date(2026, 9, 26), 0, 2)) == set()


def test_plant_with_one_shift_a_day():
    def power(local):
        if local.date() == date(2026, 9, 26) and 6 <= local.hour < 14:
            return 300
        return 300 if local.weekday() < 5 and 6 <= local.hour < 14 else 40
    assert recognised(power) == {"2026-W39"}


def test_plant_with_steady_power_and_no_data_give_no_production():
    assert recognised(lambda t: 100 + t.hour) == set()
    assert weeks_with_production(SCHEDULE.windows(START, END), {}) == set()


# --- Database ---

async def test_standstills_from_measurements_with_a_mark(admin_client, test_db_pool):
    repo = StandstillRepository(test_db_pool)
    try:
        main = await add_meter(admin_client, "main", "10.20.0.1")
        await add_meter(admin_client, "silent", "10.20.0.2")
        await add_power(test_db_pool, main, START, END, saturday_shift(date(2026, 9, 26)))

        async def kinds():
            found = await repo.get_standstills(datetime(2026, 9, 19, tzinfo=UTC), datetime(2026, 10, 5, tzinfo=UTC))
            return [(s.window.day.day, s.kind, s.marked) for s in found]

        assert await kinds() == [(18, "standstill", False), (25, "production", False), (2, "standstill", False)]

        await repo.mark_week("2026-W39", "standstill")
        await repo.mark_week("2026-W40", "production")
        assert await kinds() == [(18, "standstill", False), (25, "standstill", True), (2, "production", True)]
        await repo.mark_week("2026-W39", None)
        assert (await kinds())[1] == (25, "production", False)
    finally:
        await remove(test_db_pool)


async def test_energy_divides_the_edge_and_leaves_out_what_is_unknown(admin_client, test_db_pool):
    repo = StandstillRepository(test_db_pool)
    window = SCHEDULE.in_week_of(date(2026, 9, 26))
    before, after = window.start - timedelta(days=1), window.end + timedelta(days=1)

    try:
        ids = [await add_meter(admin_client, f"m{i}", f"10.20.1.{i}") for i in range(1, 6)]
        whole, inside, across, replaced, _ = ids
        await add_power(test_db_pool, whole, before, after, plant_power)
        # A gap within the standstill loses nothing, one across its start cannot be divided
        noon = window.start + timedelta(hours=15)
        await add_power(test_db_pool, inside, before, after, plant_power,
                        lost=(noon, noon + timedelta(hours=5)))
        await add_power(test_db_pool, across, before, after, plant_power,
                        lost=(window.start - timedelta(hours=5), window.start + timedelta(hours=5)))
        await add_power(test_db_pool, replaced, before, noon, plant_power, counter=90000)
        await add_power(test_db_pool, replaced, noon + timedelta(minutes=15), after, plant_power, counter=0)

        energy = await repo.get_energy(ids, [window])
        by_meter = {m: (round(e.kwh, 6), round(e.hours, 6)) for (_, m), e in energy.items()}
        assert by_meter == {
            whole: (56 * 40, 56), inside: (56 * 40, 56),
            across: (51 * 40, 51), replaced: (55.75 * 40, 55.75),
        }

        odd = StandstillSchedule(4, time(22, 5), 0, time(6, 0)).in_week_of(date(2026, 9, 26))
        energy = await repo.get_energy([whole], [odd])
        assert energy[("2026-W39", whole)].hours == pytest.approx(56 - 5 / 60)
    finally:
        await remove(test_db_pool)


async def test_schedule_is_remembered(test_db_pool):
    repo = StandstillRepository(test_db_pool)
    assert await repo.get_schedule() == SCHEDULE
    changed = StandstillSchedule(5, time(14, 30), 6, time(22, 0))
    try:
        await repo.save_schedule(changed)
        assert await repo.get_schedule() == changed
    finally:
        await remove(test_db_pool)
