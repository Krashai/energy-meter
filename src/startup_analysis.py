"""
Startup analysis: does switching everything on after a standstill set the highest
15-minute power of the month, which meters make it, and what could start later.

Pure calculations on 15-minute average power, the value a network operator bills.
A quarter is named by its start; all times carry a time zone.
"""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from statistics import median
from typing import Collection

QUARTER = timedelta(minutes=15)
HOUR = timedelta(hours=1)

# Machines may be switched on shortly before the planned end of the standstill
STARTUP_LEAD = HOUR
STARTUP_LENGTH = 3 * HOUR
# What the charts show and what a delayed machine may still affect
PROFILE_LEAD = 2 * HOUR
PROFILE_LENGTH = 4 * HOUR
# How far around a startup readings are needed
LOAD_LEAD = 3 * HOUR
LOAD_LENGTH = 6 * HOUR

MAX_DELAY_QUARTERS = 4
MAX_DELAYED_METERS = 4
# Smaller gains are within the usual changes from one Monday to another
MIN_GAIN_KW = 2.0
MIN_GAIN_SHARE = 0.02
MIN_RISE_KW = 1.0
MIN_RISE_SHARE = 0.03


@dataclass(frozen=True)
class Meter:
    id: int
    name: str
    location: str | None = None
    parent_id: int | None = None


Series = dict[datetime, float]


def site_meters(meters: list[Meter], site_ids: list[int]) -> list[Meter]:
    """The meters that measure the site, as the top of the tree, and all the meters below them."""
    found = [replace(m, parent_id=None) for m in meters if m.id in site_ids]
    known = {m.id for m in found}
    while below := [m for m in meters if m.parent_id in known and m.id not in known]:
        found += below
        known |= {m.id for m in below}
    return found


class Plant:
    """Splits the power of the plant into loads that add up to it exactly."""

    def __init__(self, meters: list[Meter], power: dict[int, Series]):
        self.meters = {m.id: m for m in meters}
        self.power = power
        self.children: dict[int, list[int]] = {m.id: [] for m in meters}
        self.roots: list[int] = []
        for m in meters:
            if m.parent_id in self.children:
                self.children[m.parent_id].append(m.id)
            else:
                self.roots.append(m.id)
        self._total_cache: dict[tuple[int, datetime], float | None] = {}

    def total(self, meter_id: int, quarter: datetime) -> float | None:
        """Power through a meter; when it has no reading, the sum of the meters below it."""
        key = (meter_id, quarter)
        if key not in self._total_cache:
            value = self.power.get(meter_id, {}).get(quarter)
            if value is None:
                below = [self.total(c, quarter) for c in self.children[meter_id]]
                known = [v for v in below if v is not None]
                value = sum(known) if known else None
            self._total_cache[key] = value
        return self._total_cache[key]

    def own(self, meter_id: int, quarter: datetime) -> float | None:
        """Power that no meter below accounts for; for a meter with none below, all of it."""
        total = self.total(meter_id, quarter)
        if total is None:
            return None
        return total - sum(self.total(c, quarter) or 0.0 for c in self.children[meter_id])

    def plant(self, quarter: datetime) -> float | None:
        known = [v for v in (self.total(r, quarter) for r in self.roots) if v is not None]
        return sum(known) if known else None


def quarters(start: datetime, end: datetime) -> list[datetime]:
    return [start + i * QUARTER for i in range(int((end - start) / QUARTER))]


def _typical(plant: Plant, meter_id: int, start: datetime, end: datetime) -> float | None:
    values = [v for q in quarters(start, end) if (v := plant.own(meter_id, q)) is not None]
    return median(values) if values else None


def _analyze_startup(plant: Plant, restart: datetime) -> dict | None:
    window = quarters(restart - STARTUP_LEAD, restart + STARTUP_LENGTH)
    known = {q: kw for q in window if (kw := plant.plant(q)) is not None}
    if not known:
        return None
    peak_time = max(known, key=known.__getitem__)

    before = {
        m: _typical(plant, m, restart - LOAD_LEAD, restart - STARTUP_LEAD) for m in plant.meters
    }
    after = {
        m: _typical(plant, m, restart + STARTUP_LENGTH, restart + LOAD_LENGTH) for m in plant.meters
    }
    before_kw = sum(v for v in before.values() if v is not None)
    threshold = max(MIN_RISE_KW, MIN_RISE_SHARE * (known[peak_time] - before_kw))

    loads = []
    for meter in plant.meters.values():
        base = before[meter.id]
        curve = {q: v for q in window if (v := plant.own(meter.id, q)) is not None}
        if base is None or not curve:
            continue
        rise = max(curve.values()) - base
        started_at = None
        if rise >= threshold:
            started_at = next(q for q in window if q in curve and curve[q] >= base + rise / 2)
        at_peak = curve.get(peak_time)
        loads.append({
            "meter_id": meter.id,
            "name": meter.name,
            "location": meter.location,
            # The part of a parent meter that the meters below it do not cover
            "is_remainder": bool(plant.children[meter.id]),
            "started_at": started_at,
            "before_kw": base,
            "at_peak_kw": at_peak,
            "rise_kw": None if at_peak is None else at_peak - base,
            "after_kw": after[meter.id],
        })
    loads.sort(key=lambda x: x["rise_kw"] if x["rise_kw"] is not None else float("-inf"), reverse=True)

    missing = [
        m.name for m in plant.meters.values()
        if any(q not in plant.power.get(m.id, {}) for q in window)
    ]
    after_known = [v for v in after.values() if v is not None]
    return {
        "restart": restart,
        "peak_time": peak_time,
        "peak_kw": known[peak_time],
        "before_kw": before_kw,
        "after_kw": sum(after_known) if after_known else None,
        "meters": loads,
        "missing_meters": sorted(missing),
    }


def _stood_still(startup: dict, rest_kw: float) -> bool:
    """Whether the power before a startup was nearer to the plant at rest than at work."""
    work = startup["after_kw"] if startup["after_kw"] is not None else startup["peak_kw"]
    return startup["before_kw"] < (rest_kw + work) / 2


def _simulate(plant: Plant, restart: datetime, delays: dict[int, int]) -> Series:
    """Plant power around a startup if the given meters started later by so many quarters."""
    result = {}
    first = restart - STARTUP_LEAD
    for q in quarters(restart - PROFILE_LEAD, restart + PROFILE_LENGTH):
        kw = plant.plant(q)
        if kw is None:
            continue
        if q >= first:
            for meter_id, delay in delays.items():
                now, earlier = plant.own(meter_id, q), plant.own(meter_id, q - delay * QUARTER)
                if now is not None and earlier is not None:
                    kw += earlier - now
        result[q] = kw
    return result


def _plan(plant: Plant, startups: list[dict], other_peak: float) -> dict | None:
    """
    Which meters to start later so that no startup of the month exceeds its other peaks.

    Below the highest quarter outside the startups nothing more can be gained, so only the
    excess above it counts. Meters are added one by one, each time the one that helps most.
    """
    candidates = sorted({
        load["meter_id"] for s in startups for load in s["meters"]
        if load["started_at"] is not None and not load["is_remainder"]
    })
    restarts = [s["restart"] for s in startups]

    def excess(delays: dict[int, int]) -> float:
        return sum(
            max(0.0, kw - other_peak) ** 2
            for r in restarts for kw in _simulate(plant, r, delays).values()
        )

    def highest(delays: dict[int, int]) -> float:
        return max(kw for r in restarts for kw in _simulate(plant, r, delays).values())

    initial = excess({})
    delays: dict[int, int] = {}
    current = initial
    while current > 0 and len(delays) < MAX_DELAYED_METERS:
        options = [
            # A small price for every quarter of waiting: do not delay for next to nothing
            (excess(delays | {m: d}) + 0.01 * initial * d, m, d)
            for m in candidates if m not in delays
            for d in range(1, MAX_DELAY_QUARTERS + 1)
        ]
        if not options:
            break
        cost, meter_id, delay = min(options)
        if cost >= current:
            break
        delays[meter_id] = delay
        current = excess(delays)

    before = max(s["peak_kw"] for s in startups)
    after = max(other_peak, highest(delays))
    if not delays or before - after < max(MIN_GAIN_KW, MIN_GAIN_SHARE * before):
        return None
    return {
        "moves": [
            {
                "meter_id": m,
                "name": plant.meters[m].name,
                "location": plant.meters[m].location,
                "delay_minutes": d * 15,
            }
            for m, d in sorted(delays.items(), key=lambda x: (x[1], plant.meters[x[0]].name))
        ],
        "delays": delays,
        "peak_before_kw": before,
        "peak_after_kw": after,
    }


def analyze_startups(
    meters: list[Meter],
    power: dict[int, Series],
    restarts: list[datetime],
    start: datetime,
    end: datetime,
    after_production: Collection[datetime] = (),
) -> dict:
    """
    Analyze the startups of a period (a month).

    `restarts` are the ends of standstills; only those within the period count. Those also in
    `after_production` follow a weekend with production: they count when the plant did stand
    still in the end (a Saturday shift only), not when it worked until then. `power` should
    reach LOAD_LEAD before the first and LOAD_LENGTH after the last of them.
    """
    plant = Plant(meters, power)
    startups = [
        s for r in sorted(set(restarts)) if start <= r < end
        if (s := _analyze_startup(plant, r)) is not None
    ]
    rests = [s["before_kw"] for s in startups if s["restart"] not in after_production]
    rest = median(rests) if rests else 0.0
    startups = [
        s for s in startups
        if s["restart"] not in after_production or _stood_still(s, rest)
    ]

    in_startup = {
        q for s in startups
        for q in quarters(s["restart"] - STARTUP_LEAD, s["restart"] + STARTUP_LENGTH)
    }
    recorded = {q for series in power.values() for q in series if start <= q < end}
    known = {q: kw for q in recorded if (kw := plant.plant(q)) is not None}
    outside = {q: kw for q, kw in known.items() if q not in in_startup}
    other_time = max(outside, key=outside.__getitem__) if outside else None

    highest = max(startups, key=lambda s: s["peak_kw"]) if startups else None

    plan = None
    if not known:
        verdict = "no_data"
    elif highest is None:
        verdict = "no_startups"
    elif other_time is None:
        verdict = "no_comparison"
    elif highest["peak_kw"] <= outside[other_time]:
        verdict = "not_the_peak"
    else:
        plan = _plan(plant, startups, outside[other_time])
        verdict = "start_in_turn" if plan else "level_stays_high"

    delays = plan.pop("delays") if plan else {}
    for s in startups:
        s["is_month_peak"] = s is highest and verdict in ("start_in_turn", "level_stays_high")
        planned = _simulate(plant, s["restart"], delays) if delays else {}
        s["profile"] = [
            {"time": q, "power_kw": kw, "planned_kw": planned.get(q)}
            for q, kw in _simulate(plant, s["restart"], {}).items()
        ]

    return {
        "verdict": verdict,
        "other_peak": None if other_time is None
        else {"time": other_time, "power_kw": outside[other_time]},
        "startups": startups,
        "plan": plan,
    }
