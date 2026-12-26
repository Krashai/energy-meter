"""
Plant standstill: when the plant is meant to stand still, and which weekends had production.

Shared by the reports that need to tell standstill from work. No database access here;
src/database/standstill.py loads the data and calls these functions.
"""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from statistics import median, quantiles
from typing import Iterable, Mapping, Sequence
from zoneinfo import ZoneInfo

PLANT_TZ = ZoneInfo("Europe/Warsaw")

# A weekend had production when for at least this many hours the plant drew clearly more than
# at rest: over this share of the way from its power at rest to its power on working days.
PRODUCTION_MIN_HOURS = 4
PRODUCTION_LEVEL = 0.4
# Below this ratio of working to resting power the two cannot be told apart
MIN_CONTRAST = 1.3


@dataclass(frozen=True)
class StandstillWindow:
    """One standstill. `start` and `end` are in UTC, `end` is exclusive."""

    start: datetime
    end: datetime

    @property
    def day(self) -> date:
        """Local date on which the standstill starts; identifies it in the API."""
        return self.start.astimezone(PLANT_TZ).date()

    @property
    def week(self) -> str:
        """ISO week of the start, e.g. 2026-W51: stays the same when the hours are changed."""
        year, week, _ = self.day.isocalendar()
        return f"{year}-W{week:02d}"

    @property
    def hours(self) -> float:
        """Real length: an hour less or more when the clocks change."""
        return (self.end - self.start).total_seconds() / 3600

    def contains(self, moment: datetime) -> bool:
        return self.start <= moment < self.end


@dataclass(frozen=True)
class StandstillSchedule:
    """Weekly standstill in local time. Weekdays as in Python: Monday is 0."""

    start_weekday: int = 4
    start_time: time = time(22, 0)
    end_weekday: int = 0
    end_time: time = time(6, 0)

    def __post_init__(self) -> None:
        length = self._length_days() * 24 * 60 + _minutes(self.end_time) - _minutes(self.start_time)
        if not 60 <= length <= 6 * 24 * 60:
            raise ValueError("Standstill must last from 1 hour to 6 days")

    def _length_days(self) -> int:
        days = (self.end_weekday - self.start_weekday) % 7
        return 7 if days == 0 and self.end_time <= self.start_time else days

    def in_week_of(self, day: date) -> StandstillWindow:
        """The standstill that starts in the same Monday-to-Sunday week as `day`."""
        start_day = day - timedelta(days=day.weekday()) + timedelta(days=self.start_weekday)
        end_day = start_day + timedelta(days=self._length_days())
        return StandstillWindow(
            datetime.combine(start_day, self.start_time, PLANT_TZ).astimezone(timezone.utc),
            datetime.combine(end_day, self.end_time, PLANT_TZ).astimezone(timezone.utc),
        )

    def last_completed(self, now: datetime) -> StandstillWindow:
        day = now.astimezone(PLANT_TZ).date()
        while (window := self.in_week_of(day)).end > now:
            day -= timedelta(weeks=1)
        return window

    def windows(self, start: datetime, end: datetime) -> list[StandstillWindow]:
        """Every standstill that overlaps the period, oldest first, not cut to the period."""
        day = start.astimezone(PLANT_TZ).date() - timedelta(weeks=1)
        found = []
        while (window := self.in_week_of(day)).start < end:
            if window.end > start:
                found.append(window)
            day += timedelta(weeks=1)
        return found


def _minutes(t: time) -> int:
    return t.hour * 60 + t.minute


def weeks_with_production(
    windows: Sequence[StandstillWindow], hourly_kw: Mapping[datetime, float]
) -> set[str]:
    """
    Recognise standstills during which the plant worked, from its hourly power.

    `hourly_kw` maps the start of an hour to the mean power of the whole plant and must cover
    the windows and the working days around them. Returns the `week` of each such window.
    """
    inside: dict[str, list[float]] = {w.week: [] for w in windows}
    working: list[float] = []
    for hour, kw in hourly_kw.items():
        window = next((w for w in windows if w.contains(hour)), None)
        if window:
            inside[window.week].append(kw)
        else:
            working.append(kw)

    # The quietest quarter of a weekend is rest even if one shift came to work, and the busiest
    # quarter of the working days is work even in a plant with a single shift.
    at_rest = [_quartile(values, 0) for values in inside.values() if len(values) >= 4]
    if not at_rest or len(working) < 4:
        return set()
    rest, work = median(at_rest), _quartile(working, 2)
    if work < rest * MIN_CONTRAST:
        return set()
    level = rest + PRODUCTION_LEVEL * (work - rest)
    return {
        week for week, values in inside.items()
        if sum(kw > level for kw in values) >= PRODUCTION_MIN_HOURS
    }


def _quartile(values: Iterable[float], index: int) -> float:
    return quantiles(values, n=4, method="inclusive")[index]
