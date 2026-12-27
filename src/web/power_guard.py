"""
Power Guard screen: how the running quarter-hour will close against the contracted power,
which loads have just gone up, and the quarters of a month that went over the limit.

Only reads. Uses the forecast and the thresholds of src/loops/power_guard.py, so the screen
and the alarms agree.
"""

from datetime import datetime, timedelta, timezone
from itertools import pairwise
from typing import Annotated

from asyncpg import Pool
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import AwareDatetime, BaseModel

from src.database.connection import get_pool
from src.database.power_guard_repository import QUARTER, PowerGuardRepository
from src.database.repository import LIVE_READING_MAX_AGE, MeterRepository, SettingsRepository
from src.loops.power_guard import (
    calculate_forecast,
    calculate_time_remaining,
    determine_alert_type,
    get_billing_window_start,
)
from src.models import AlertType, TopologyNode
from src.web.deps import get_current_user

router = APIRouter(
    prefix="/power-guard", tags=["Power Guard"], dependencies=[Depends(get_current_user)])

Readings = list[tuple[datetime, float]]

TRAJECTORY_STEP = timedelta(seconds=30)
# A load has "just" gone up when it takes more than it did 5 minutes ago
RISE_AGE = timedelta(minutes=5)
RISE_BASE = timedelta(seconds=90)  # averaged, so that one odd reading does not decide
RISE_MIN_KW = 2.0
RISE_MIN_SHARE = 0.01  # of the limit
RISING_LOADS = 5
# The archiver needs a moment to store a quarter that has just ended
ARCHIVE_DELAY = timedelta(minutes=1)


class TrajectoryPoint(BaseModel):
    """Energy used so far as the average power of the whole quarter: x 4, in kW."""
    seconds: int
    kw: float


class RisingLoad(BaseModel):
    meter_id: int
    name: str
    location: str | None
    rise_kw: float
    current_kw: float | None
    unmetered: bool  # the rise is at this meter but at none of the meters below it


class PowerGuardLive(BaseModel):
    name: str
    measured_by: list[str]  # the meters added up
    limit_kw: float | None  # None: the contracted power of the connection is not set
    window_start: datetime
    seconds_remaining: int
    silent_meters: list[str]  # without them there is no forecast: it would come out too low
    incomplete: bool  # a gap in the readings of this quarter
    current_kw: float | None = None
    forecast_kw: float | None = None
    level: AlertType | None = None
    allowed_kw: float | None = None  # at this power until the end the quarter closes at the limit
    shed_kw: float | None = None
    limit_used_up: bool = False  # over the limit even with everything switched off
    trajectory: list[TrajectoryPoint] = []
    has_submeters: bool = False
    rising: list[RisingLoad] = []


class QuarterOverLimit(BaseModel):
    start: datetime
    avg_kw: float
    excess_kw: float


class PowerGuardHistory(BaseModel):
    limit_kw: float | None
    quarters: int
    missing_quarters: int  # without data, so an excess there would not be seen
    peak_kw: float | None
    peak_start: datetime | None
    over_limit: list[QuarterOverLimit]


class Target(BaseModel):
    """What the limit applies to: one meter, or the meters that measure the connection."""
    name: str
    meter_ids: list[int]
    limit_kw: float | None


async def get_target(
    pool: Annotated[Pool, Depends(get_pool)], meter_id: int | None = None
) -> Target:
    if meter_id is None:
        site = await SettingsRepository(pool).get_site_connection()
        if not site["meter_ids"]:
            raise HTTPException(status_code=404, detail="No meters measure the connection.")
        return Target(name="Przyłącze", meter_ids=site["meter_ids"],
                      limit_kw=site["contracted_power_kw"])
    meter = await MeterRepository(pool).get_meter_by_id(meter_id)
    if meter is None:
        raise HTTPException(status_code=404, detail=f"Meter with ID {meter_id} not found.")
    return Target(name=meter.name, meter_ids=[meter.id], limit_kw=meter.contracted_power_kw)


def energy_until(readings: Readings, start: datetime, now: datetime, until: datetime) -> float:
    """
    Energy in kWh from the start of the quarter. With until = now this is the sum made by
    MeasurementRepository.calculate_energy_in_window, which the alarms use.
    """
    samples = [(start, readings[0][1]), *readings, (now, readings[-1][1])]
    kwh = 0.0
    for (t0, p0), (t1, p1) in pairwise(samples):
        if t0 >= until:
            break
        if t1 > until:
            p1 = p0 + (p1 - p0) * ((until - t0) / (t1 - t0))
            t1 = until
        kwh += (p0 + p1) / 2 * (t1 - t0).total_seconds() / 3600
    return kwh


def find_rising(
    nodes: list[TopologyNode], top_ids: list[int],
    before: dict[int, float], current: dict[int, float], min_rise_kw: float,
) -> tuple[bool, list[RisingLoad]]:
    """Return whether there are meters below top_ids, and the loads that went up most."""
    children: dict[int, list[TopologyNode]] = {}
    for node in nodes:
        children.setdefault(node.parent_meter_id, []).append(node)
    below = [node for node in nodes if node.id in top_ids]
    for node in below:  # grows while it is walked
        below.extend(children.get(node.id, []))
    if not any(node.id in children for node in below):
        return False, []

    rise = {id_: current[id_] - before[id_] for id_ in current if id_ in before}
    found = []
    for node in below:
        if node.id not in rise:
            continue
        under = children.get(node.id, [])
        # A board only carries the rise of the loads below it: count what they do not explain
        own = rise[node.id] - sum(rise.get(child.id, 0.0) for child in under)
        if own >= min_rise_kw:
            found.append(RisingLoad(
                meter_id=node.id, name=node.name, location=node.location, rise_kw=round(own, 1),
                current_kw=None if under else round(current[node.id], 1), unmetered=bool(under)))
    found.sort(key=lambda load: load.rise_kw, reverse=True)
    return True, found[:RISING_LOADS]


async def build_live(pool: Pool, target: Target, now: datetime) -> PowerGuardLive:
    repo = PowerGuardRepository(pool)
    nodes = await MeterRepository(pool).get_meter_tree()
    window_start = get_billing_window_start(now)
    readings = await repo.get_readings(
        target.meter_ids, min(window_start, now - LIVE_READING_MAX_AGE), now)
    names = {node.id: node.name for node in nodes}
    silent = [id_ for id_, r in readings.items() if not r or r[-1][0] < now - LIVE_READING_MAX_AGE]

    limit = target.limit_kw
    remaining = calculate_time_remaining(now)
    live = PowerGuardLive(
        name=target.name, measured_by=[names.get(id_, target.name) for id_ in target.meter_ids],
        limit_kw=limit,
        window_start=window_start, seconds_remaining=remaining,
        silent_meters=[names.get(id_, target.name) for id_ in silent], incomplete=False)
    if silent:
        return live

    # In the first seconds of a quarter the last reading is still from the previous one
    window = {id_: [s for s in r if s[0] >= window_start] or [(window_start, r[-1][1])]
              for id_, r in readings.items()}
    live.incomplete = any(
        t1 - t0 > LIVE_READING_MAX_AGE
        for r in window.values() for t0, t1 in pairwise([window_start, *(t for t, _ in r)]))

    def used(until: datetime) -> float:
        return sum(energy_until(r, window_start, now, until) for r in window.values())

    power = sum(r[-1][1] for r in window.values())
    energy = used(now)
    forecast = calculate_forecast(power, energy, remaining)
    live.current_kw = round(power, 1)
    live.forecast_kw = round(forecast * 4, 1)

    moments = [window_start]
    while moments[-1] + TRAJECTORY_STEP < now:
        moments.append(moments[-1] + TRAJECTORY_STEP)
    live.trajectory = [
        TrajectoryPoint(seconds=int((t - window_start).total_seconds()), kw=round(used(t) * 4, 1))
        for t in [*moments, now]]

    if limit:
        live.level = determine_alert_type(forecast, limit)
        left = limit / 4 - energy
        live.limit_used_up = left < 0
        if left >= 0 and remaining > 0:
            allowed = left / (remaining / 3600)
            live.allowed_kw = round(allowed, 1)
            live.shed_kw = round(max(0.0, power - allowed), 1)

    everything = [node.id for node in nodes]
    before = await repo.get_average_power(everything, now - RISE_AGE - RISE_BASE, now - RISE_AGE)
    latest = await repo.get_readings(everything, now - LIVE_READING_MAX_AGE, now)
    live.has_submeters, live.rising = find_rising(
        nodes, target.meter_ids, before, {id_: r[-1][1] for id_, r in latest.items() if r},
        max(RISE_MIN_KW, RISE_MIN_SHARE * (limit or 0)))
    return live


@router.get("/live", response_model=PowerGuardLive, summary="Forecast of the running quarter-hour")
async def get_live(
    target: Annotated[Target, Depends(get_target)],
    pool: Annotated[Pool, Depends(get_pool)],
):
    """For the given meter, or for the whole connection without meter_id."""
    return await build_live(pool, target, datetime.now(timezone.utc))


@router.get("/history", response_model=PowerGuardHistory, summary="Quarters over the limit")
async def get_history(
    target: Annotated[Target, Depends(get_target)],
    pool: Annotated[Pool, Depends(get_pool)],
    date_from: Annotated[AwareDatetime, Query()],
    date_to: Annotated[AwareDatetime, Query()],
):
    """
    Finished quarters in the period, judged by the current limit: past limits are not stored.
    """
    if not timedelta(0) < date_to - date_from <= timedelta(days=366):
        raise HTTPException(
            status_code=422, detail="date_from must be before date_to, at most 366 days apart")
    quarters = await PowerGuardRepository(pool).get_quarters(target.meter_ids, date_from, date_to)
    finished = min(date_to, datetime.now(timezone.utc) - ARCHIVE_DELAY) - date_from
    peak = max(quarters, key=lambda q: q[1], default=(None, None))
    limit = target.limit_kw
    return PowerGuardHistory(
        limit_kw=limit,
        quarters=len(quarters),
        missing_quarters=max(0, finished // QUARTER - len(quarters)),
        peak_start=peak[0],
        peak_kw=None if peak[1] is None else round(peak[1], 1),
        over_limit=[
            QuarterOverLimit(start=start, avg_kw=round(kw, 1), excess_kw=round(kw - limit, 1))
            for start, kw in reversed(quarters) if limit and round(kw, 1) > limit
        ],
    )
