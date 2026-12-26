"""Startup analysis endpoint: is the peak of the month made by the start after a standstill."""

import asyncio
from datetime import datetime, timezone
from typing import Annotated, Literal

from asyncpg import Pool
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from src.database.connection import get_pool
from src.database.quarter_power import get_quarter_power
from src.database.repository import MeterRepository
from src.database.standstill import StandstillRepository
from src.models import User
from src.standstill import PLANT_TZ
from src.startup_analysis import LOAD_LEAD, LOAD_LENGTH, Meter, analyze_startups
from src.web.deps import get_current_user

router = APIRouter(tags=["Reports"])


class StartupLoad(BaseModel):
    """What one meter added to a startup; loads of one startup add up to the whole plant."""
    meter_id: int
    name: str
    location: str | None
    is_remainder: bool  # the part of a parent meter not covered by the meters below it
    started_at: datetime | None
    before_kw: float
    at_peak_kw: float | None
    rise_kw: float | None
    after_kw: float | None


class ProfilePoint(BaseModel):
    time: datetime
    power_kw: float
    planned_kw: float | None


class Startup(BaseModel):
    restart: datetime
    peak_time: datetime
    peak_kw: float
    before_kw: float
    after_kw: float | None
    is_month_peak: bool
    meters: list[StartupLoad]
    missing_meters: list[str]
    profile: list[ProfilePoint]


class PowerAt(BaseModel):
    time: datetime
    power_kw: float


class DelayedStart(BaseModel):
    meter_id: int
    name: str
    location: str | None
    delay_minutes: int


class StartupPlan(BaseModel):
    moves: list[DelayedStart]
    peak_before_kw: float
    peak_after_kw: float


class StartupReport(BaseModel):
    month: str
    verdict: Literal[
        "no_data", "no_startups", "no_comparison", "not_the_peak", "level_stays_high", "start_in_turn"
    ]
    other_peak: PowerAt | None
    startups: list[Startup]
    plan: StartupPlan | None


def month_bounds(month: str) -> tuple[datetime, datetime]:
    """Start and end of a "YYYY-MM" month in Polish time."""
    year, number = (int(part) for part in month.split("-"))
    start = datetime(year, number, 1, tzinfo=PLANT_TZ)
    end = datetime(year + number // 12, number % 12 + 1, 1, tzinfo=PLANT_TZ)
    return start.astimezone(timezone.utc), end.astimezone(timezone.utc)


@router.get(
    "/reports/startup",
    response_model=StartupReport,
    summary="Startups after standstills and their share in the peak of the month",
)
async def get_startup_report(
    month: Annotated[str, Query(pattern=r"^20\d\d-(0[1-9]|1[0-2])$", examples=["2026-12"])],
    pool: Annotated[Pool, Depends(get_pool)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    start, end = month_bounds(month)
    active = await MeterRepository(pool).get_active_meters()
    meters = [Meter(m.id, m.name, m.location, m.parent_meter_id) for m in active]
    power = await get_quarter_power(
        pool, [m.id for m in meters], start - LOAD_LEAD, end + LOAD_LENGTH
    )
    standstills = await StandstillRepository(pool).get_standstills(start, end)
    # After a weekend with production there is nothing to start up
    restarts = [s.window.end for s in standstills if s.kind == "standstill"]
    # Seconds of calculation for many meters: keep them out of the event loop
    result = await asyncio.to_thread(analyze_startups, meters, power, restarts, start, end)
    return {"month": month, **result}
