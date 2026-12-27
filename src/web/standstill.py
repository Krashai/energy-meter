"""Standstill report: what the plant uses when it does not work, compared with earlier weekends."""

from datetime import date, datetime, time, timedelta, timezone
from statistics import median
from typing import Literal

from asyncpg import Pool
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from src.database.connection import get_pool
from src.database.repository import MeterRepository, SettingsRepository
from src.database.standstill import MeterEnergy, Standstill, StandstillRepository, WeekendKind
from src.models import User
from src.standstill import StandstillSchedule, StandstillWindow
from src.web.deps import get_admin_user, get_current_user

HISTORY = 12        # earlier weekends shown
COMPARED = 8        # the latest of them with a normal standstill make the usual level
MIN_COMPARED = 2
MIN_COVERAGE = 0.9  # a weekend with less measured time is not judged or compared with
# Power differs from the usual when it does so by both
DIFFERENCE_KW = 1.0
DIFFERENCE_SHARE = 0.2

HHMM = r"^([01]\d|2[0-3]):[0-5]\d$"


class Schedule(BaseModel):
    """Weekdays: 0 is Monday. Times are Polish local time."""

    start_weekday: int = Field(ge=0, le=6)
    start_time: str = Field(pattern=HHMM)
    end_weekday: int = Field(ge=0, le=6)
    end_time: str = Field(pattern=HHMM)


class WeekendMark(BaseModel):
    kind: WeekendKind | None = Field(description="null: recognise from the measurements")


class Weekend(BaseModel):
    date: date
    start: datetime
    end: datetime
    kind: WeekendKind
    marked: bool
    avg_kw: float | None = Field(description="Whole plant; null when data is missing")
    kwh: float | None


class Usage(BaseModel):
    kwh: float | None
    cost: float | None
    avg_kw: float | None
    typical_kw: float | None = Field(description="Median of the compared weekends")
    diff_kw: float | None
    diff_cost: float | None = Field(description="Cost of the difference during this standstill")
    yearly_cost: float | None = Field(description="Cost of the average power over 52 standstills")
    status: Literal["higher", "lower", "usual", "unknown"]


class MeterUsage(Usage):
    id: int
    name: str
    location: str | None
    parent_meter_id: int | None
    has_submeters: bool
    complete: bool


class HourPoint(BaseModel):
    time: datetime
    kw: float | None
    typical_kw: float | None


class StandstillReport(BaseModel):
    schedule: Schedule
    price_kwh: float
    currency: str
    weekend: Weekend
    older: date | None
    newer: date | None
    compared: int
    main_meters: list[str] = Field(description="Meters added up as the whole plant")
    missing_meters: list[str] = Field(description="Main meters without enough data this weekend")
    plant: Usage
    meters: list[MeterUsage]
    history: list[Weekend] = Field(description="Oldest first, ends with the shown weekend")
    hourly: list[HourPoint]


router = APIRouter(prefix="/reports/standstill", tags=["Reports"])


def get_repo(pool: Pool = Depends(get_pool)) -> StandstillRepository:
    return StandstillRepository(pool)


def _window_of(schedule: StandstillSchedule, day: date, now: datetime) -> StandstillWindow:
    # The first check keeps the date arithmetic within the calendar
    if not 2000 <= day.year <= now.year or (window := schedule.in_week_of(day)).end > now:
        raise HTTPException(status_code=422, detail="No completed standstill in that week.")
    return window


@router.get("", response_model=StandstillReport, summary="Energy used during a standstill")
async def get_standstill_report(
    weekend: date | None = None,
    pool: Pool = Depends(get_pool),
    repo: StandstillRepository = Depends(get_repo),
    _: User = Depends(get_current_user),
):
    """The standstill in the week of the given date, by default the last completed one."""
    now = datetime.now(timezone.utc)
    schedule = await repo.get_schedule()
    last = schedule.last_completed(now)
    window = _window_of(schedule, weekend, now) if weekend else last
    windows = [schedule.in_week_of(window.day - timedelta(weeks=n)) for n in range(HISTORY, -1, -1)]

    app_settings = await SettingsRepository(pool).get_settings()
    meters = await MeterRepository(pool).get_active_meters()
    energy = await repo.get_energy([m.id for m in meters], windows)

    main = [m for m in meters if m.parent_meter_id is None]
    counted = [m for m in main if _measured(energy, window, m.id)]
    ids = [m.id for m in counted]
    recognised_from = await repo.get_hourly_power([m.id for m in main], windows[0].start, window.end)
    standstills = await repo.classify(windows, recognised_from, schedule)
    hourly = await repo.get_hourly_power(ids, windows[0].start, window.end, require_all=True)

    current = standstills[-1]
    normal = [s.window for s in standstills[:-1] if s.kind == "standstill"]
    price = app_settings["energy_price_kwh"]

    plant = {w.week: _together(energy, w, ids) for w in windows}
    compared = [w for w in normal if plant[w.week]][-COMPARED:]

    def usage(of: dict[str, MeterEnergy | None]) -> dict:
        earlier = [e.avg_kw for w in normal if (e := of[w.week])][-COMPARED:]
        return _usage(of[window.week], earlier, window, price, judged=current.kind == "standstill")

    parents = {m.parent_meter_id for m in meters}
    rows = []
    for m in meters:
        values = usage({w.week: _measured(energy, w, m.id) for w in windows})
        partial = energy.get((window.week, m.id))
        complete = values["kwh"] is not None
        if not complete and partial:  # show what is known, without judging it
            values |= {"kwh": round(partial.kwh, 1), "cost": round(partial.kwh * price, 2)}
        rows.append(MeterUsage(
            id=m.id, name=m.name, location=m.location, parent_meter_id=m.parent_meter_id,
            has_submeters=m.id in parents, complete=complete, **values))

    has_older = any((w.week, m.id) in energy for w in windows[:-1] for m in meters)
    return StandstillReport(
        schedule=_to_api(schedule), price_kwh=price, currency=app_settings["currency"],
        weekend=_weekend(current, plant),
        older=windows[-2].day if has_older else None,
        newer=None if window == last else schedule.in_week_of(window.day + timedelta(weeks=1)).day,
        compared=len(compared),
        main_meters=[m.name for m in counted],
        missing_meters=[m.name for m in main if m not in counted],
        plant=Usage(**usage(plant)),
        meters=rows,
        history=[_weekend(s, plant) for s in standstills],
        hourly=_hourly(window, compared, hourly),
    )


@router.put("/schedule", status_code=204, summary="Change the hours of the standstill")
async def update_schedule(
    data: Schedule,
    repo: StandstillRepository = Depends(get_repo),
    _: User = Depends(get_admin_user),
):
    try:
        schedule = StandstillSchedule(
            data.start_weekday, time.fromisoformat(data.start_time),
            data.end_weekday, time.fromisoformat(data.end_time))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    await repo.save_schedule(schedule)
    return Response(status_code=204)


@router.put("/weekends/{day}", status_code=204, summary="Mark a weekend as production or standstill")
async def mark_weekend(
    day: date,
    data: WeekendMark,
    repo: StandstillRepository = Depends(get_repo),
    _: User = Depends(get_admin_user),
):
    window = _window_of(await repo.get_schedule(), day, datetime.now(timezone.utc))
    await repo.mark_week(window.week, data.kind)
    return Response(status_code=204)


# --- Calculations ---

def _measured(energy: dict, window: StandstillWindow, meter_id: int) -> MeterEnergy | None:
    """Energy of a meter, if enough of the window was measured to judge it."""
    e = energy.get((window.week, meter_id))
    return e if e and e.hours >= MIN_COVERAGE * window.hours else None


def _together(energy: dict, window: StandstillWindow, ids: list[int]) -> MeterEnergy | None:
    """The meters added up. None unless all have data: part of the plant would look like a saving."""
    parts = [_measured(energy, window, i) for i in ids]
    if not parts or None in parts:
        return None
    # Hours that are the whole window, so that avg_kw is the sum of the averages
    return MeterEnergy(sum(p.avg_kw for p in parts) * window.hours, window.hours)


def _usage(
    e: MeterEnergy | None, earlier: list[float], window: StandstillWindow, price: float, judged: bool
) -> dict:
    typical = median(earlier) if len(earlier) >= MIN_COMPARED else None
    diff = e.avg_kw - typical if e and typical is not None and judged else None
    if diff is None:
        status = "unknown"
    elif abs(diff) < max(DIFFERENCE_KW, DIFFERENCE_SHARE * typical):
        status = "usual"
    else:
        status = "higher" if diff > 0 else "lower"

    def rounded(value: float | None, digits: int) -> float | None:
        return None if value is None else round(value, digits)

    return {
        "kwh": rounded(e and e.kwh, 1),
        "cost": rounded(e and e.kwh * price, 2),
        "avg_kw": rounded(e and e.avg_kw, 2),
        "typical_kw": rounded(typical, 2),
        "diff_kw": rounded(diff, 2),
        "diff_cost": rounded(None if diff is None else diff * window.hours * price, 2),
        "yearly_cost": rounded(e.avg_kw * window.hours * 52 * price if e and judged else None, 0),
        "status": status,
    }


def _weekend(s: Standstill, plant: dict[str, MeterEnergy | None]) -> Weekend:
    e = plant[s.window.week]
    return Weekend(
        date=s.window.day, start=s.window.start, end=s.window.end, kind=s.kind, marked=s.marked,
        avg_kw=round(e.avg_kw, 2) if e else None, kwh=round(e.kwh, 1) if e else None)


def _hourly(
    window: StandstillWindow, compared: list[StandstillWindow], hourly_kw: dict[datetime, float]
) -> list[HourPoint]:
    """The window hour by hour beside the median of the same hours of the compared weekends."""
    hour = timedelta(hours=1)
    first = window.start.replace(minute=0)
    points = []
    while (t := first + len(points) * hour) < window.end:
        earlier = [
            kw for w in compared
            if (kw := hourly_kw.get(w.start.replace(minute=0) + len(points) * hour)) is not None]
        kw = hourly_kw.get(t)
        points.append(HourPoint(
            time=t, kw=None if kw is None else round(kw, 2),
            typical_kw=round(median(earlier), 2) if len(earlier) >= MIN_COMPARED else None))
    return points


def _to_api(s: StandstillSchedule) -> Schedule:
    return Schedule(
        start_weekday=s.start_weekday, start_time=f"{s.start_time:%H:%M}",
        end_weekday=s.end_weekday, end_time=f"{s.end_time:%H:%M}")
