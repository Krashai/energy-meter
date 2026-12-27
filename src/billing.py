"""
Monthly statement of the site, to compare with the electricity invoice.

Follows the settlement rules of Polish distributors (regulation Dz.U. 2022 poz. 2505): power is
the average of 15 minutes, its excess is taken once an hour and the ten largest are charged;
inductive reactive energy is free up to tg φ0, capacitive never is.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

from src.standstill import PLANT_TZ

if TYPE_CHECKING:
    from src.database.standstill import Standstill

QUARTER = timedelta(minutes=15)
TG_PHI_LIMIT = 0.4  # tg φ0 that applies unless the contract states a lower one
CHARGED_EXCESSES = 10
# A longer step between two readings hides the power of the single quarters inside it
LONGEST_STEP = timedelta(minutes=16)
# The reading that closes a quarter is saved a moment after it
READING_DELAY = timedelta(minutes=2)


@dataclass(frozen=True)
class CounterReading:
    """Counters of one meter at a moment; reactive ones may be missing."""
    time: datetime
    active_kwh: float
    inductive_kvarh: float | None = None
    capacitive_kvarh: float | None = None


def month_bounds(month: str) -> tuple[datetime, datetime]:
    """Return the start and the end of a month ("2026-11") in the time zone of the plant, as UTC."""
    year, number = map(int, month.split("-"))
    start = datetime(year, number, 1, tzinfo=PLANT_TZ)
    end = datetime(year + number // 12, number % 12 + 1, 1, tzinfo=PLANT_TZ)
    return start.astimezone(timezone.utc), end.astimezone(timezone.utc)


def _delta(before: float | None, after: float | None) -> float | None:
    if before is None or after is None:
        return None
    return max(after - before, 0.0)  # negative = counter reset (replaced meter)


class _MeterMonth:
    """Energy of one meter, spread over the quarters of the period."""

    def __init__(self, readings: Sequence[CounterReading], start: datetime, quarters: int):
        self.kwh = [0.0] * quarters
        self.measured = [False] * quarters
        self.inductive: float | None = None
        self.capacitive: float | None = None
        end = start + quarters * QUARTER

        for before, after in zip(readings, readings[1:]):
            step = after.time - before.time
            begin, finish = max(before.time, start), min(after.time, end)
            if begin >= finish:
                continue
            # Energy used while readings were missing is spread evenly over the gap, so that
            # a gap at the turn of the month is shared between both months
            active = _delta(before.active_kwh, after.active_kwh) or 0.0
            for i in range((begin - start) // QUARTER, -((start - finish) // QUARTER)):
                quarter = start + i * QUARTER
                overlap = min(finish, quarter + QUARTER) - max(begin, quarter)
                self.kwh[i] += active * (overlap / step)
                self.measured[i] = step <= LONGEST_STEP
            share = (finish - begin) / step
            inductive = _delta(before.inductive_kvarh, after.inductive_kvarh)
            capacitive = _delta(before.capacitive_kvarh, after.capacitive_kvarh)
            if inductive is not None:
                self.inductive = (self.inductive or 0.0) + inductive * share
            if capacitive is not None:
                self.capacitive = (self.capacitive or 0.0) + capacitive * share


def _total(values: Iterable[float | None]) -> float | None:
    """Sum, or None when any part is unknown."""
    values = list(values)
    return None if not values or None in values else sum(values)


def monthly_statement(
    month: str,
    readings: dict[int, Sequence[CounterReading]],
    contracted_power_kw: float | None,
    rate: float,
    now: datetime,
    standstills: "Sequence[Standstill]" = (),
) -> dict:
    """
    Settle one month of the meters that together measure the site.

    The readings of each meter are sorted by time and reach past both ends of the month, to the
    nearest reading outside it. A month in progress is settled up to the last full quarter.
    """
    start, end = month_bounds(month)
    until = min(end, now - READING_DELAY)
    quarters = max((until - start) // QUARTER, 0)
    # A meter without any reading in the month (not installed yet, silent) is named in the
    # statement, but must not turn the whole month into a gap
    covered = {
        i for i, r in readings.items()
        if len(r) > 1 and r[0].time < start + quarters * QUARTER and r[-1].time > start
    }
    has_data = quarters > 0 and bool(covered)
    meters = {i: _MeterMonth(readings[i], start, quarters) for i in readings if i in covered}

    power = [4 * sum(m.kwh[q] for m in meters.values()) for q in range(quarters)]
    measured = sum(all(m.measured[q] for m in meters.values()) for q in range(quarters)) if meters else 0

    kwh = sum(power) / 4
    peak = max(range(quarters), key=power.__getitem__) if has_data else None
    inductive = _total(m.inductive for m in meters.values())
    capacitive = _total(m.capacitive for m in meters.values())

    excess = None
    if contracted_power_kw is not None and has_data:
        over = [max(p - contracted_power_kw, 0.0) for p in power]
        hourly = sorted((max(over[i:i + 4]) for i in range(0, quarters, 4)), reverse=True)
        excess = {
            "quarters": sum(x > 0 for x in over),
            "max_kw": round(hourly[0], 2),
            "charged_kw": round(sum(hourly[:CHARGED_EXCESSES]), 2),
        }

    stood = [
        any(s.kind == "standstill" and s.window.contains(start + q * QUARTER) for s in standstills)
        for q in range(quarters)
    ]
    begun = [s for s in standstills if s.window.start < until and s.window.end > start]
    standstill_kwh = sum(p for p, at_rest in zip(power, stood) if at_rest) / 4

    return {
        "month": month,
        "period_start": start,
        "period_end": end,
        "in_progress": now < end,
        "has_data": has_data,
        "quarters": quarters,
        "incomplete_quarters": quarters - measured,
        "energy_kwh": round(kwh, 2),
        "rate_pln_per_kwh": rate,
        "cost_pln": round(kwh * rate, 2),
        "contracted_power_kw": contracted_power_kw,
        "peak_kw": None if peak is None else round(power[peak], 2),
        "peak_time": None if peak is None else start + peak * QUARTER,
        "excess": excess,
        "inductive_kvarh": None if inductive is None else round(inductive, 2),
        "capacitive_kvarh": None if capacitive is None else round(capacitive, 2),
        "tg_phi": None if inductive is None or kwh <= 0 else round(inductive / kwh, 3),
        "tg_phi_limit": TG_PHI_LIMIT,
        "inductive_excess_kvarh": None if inductive is None else round(max(inductive - TG_PHI_LIMIT * kwh, 0.0), 2),
        "standstill": {
            "count": sum(s.kind == "standstill" for s in begun),
            "production_count": sum(s.kind == "production" for s in begun),
            "energy_kwh": round(standstill_kwh, 2),
            "cost_pln": round(standstill_kwh * rate, 2),
            "share_pct": round(100 * standstill_kwh / kwh, 1) if kwh > 0 else None,
        },
        "meters": [
            {"meter_id": i, "energy_kwh": round(sum(meters[i].kwh), 2) if i in meters else None}
            for i in readings
        ],
    }
