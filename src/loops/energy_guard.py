"""
EnergyGuard Loop - continuous harmonic distortion monitoring.

Implements the 3-step harmonic source detection protocol:
1. Monitor THD_U on topology root meters (one per substation)
2. Rank child meters by harmonic current I_h = I_RMS x THD_I / 100
3. Correlate delta-I_h with delta-P to distinguish culprits from victims

A culprit keeps that status until its root's alarm ends: a load that runs steadily shows
no delta any more, but is still the source. A board that only carries the current of a
culprit below it is not a culprit itself.
"""

import asyncio
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

from asyncpg import Pool

from src.logging_config import get_logger
from src.database.repository import MeterRepository, SettingsRepository

logger = get_logger(__name__)

CULPRIT_DELTA_P_KW = 2.0
LOOP_INTERVAL_SECONDS = 30


@dataclass
class MeterHarmonicStatus:
    meter_id: int
    thd_voltage_avg: float
    harmonic_current_a: Optional[float]
    is_root_alarmed: bool
    is_culprit: bool
    last_updated: datetime


class EnergyGuardState:
    """In-memory singleton holding the latest EnergyGuard analysis results.

    asyncio is single-threaded; dict assignment is atomic under CPython.
    No locking is needed — update_all replaces the dict reference atomically.
    """

    _instance: Optional['EnergyGuardState'] = None

    def __init__(self) -> None:
        self._statuses: dict[int, MeterHarmonicStatus] = {}

    @classmethod
    def get(cls) -> 'EnergyGuardState':
        if cls._instance is None:
            cls._instance = EnergyGuardState()
        return cls._instance

    def update_all(self, statuses: dict[int, MeterHarmonicStatus]) -> None:
        self._statuses = dict(statuses)

    def get_status(self, meter_id: int) -> Optional[MeterHarmonicStatus]:
        return self._statuses.get(meter_id)


def _mean(row: dict, *keys: str) -> Optional[float]:
    """Average of the phases that have a value. A meter reports NaN for one it cannot measure."""
    values = [float(row[k]) for k in keys if row.get(k) is not None and not math.isnan(row[k])]
    return sum(values) / len(values) if values else None


def _calc_ih(row: dict) -> Optional[float]:
    """Compute harmonic current I_h = I_RMS * THD_I_avg / 100. Returns None when data is absent."""
    current = _mean(row, 'current_avg')
    if current is None:
        current = _mean(row, 'current_l1', 'current_l2', 'current_l3')
    thd = _mean(row, 'thd_current_l1', 'thd_current_l2', 'thd_current_l3')
    if current is None or thd is None:
        return None
    return current * thd / 100.0


def _calc_thd_voltage_avg(row: dict) -> Optional[float]:
    """Compute average THD_U across three phases."""
    return _mean(row, 'thd_voltage_l1', 'thd_voltage_l2', 'thd_voltage_l3')


def _analyze_window(readings: list[dict]) -> tuple[Optional[float], float, float]:
    """
    Analyze correlation window readings.
    Returns (current_I_h or None, delta_I_h, delta_P_kw).
    A single reading yields delta_ih=0 / delta_p=0 (safe: no culprit classification possible).
    """
    if not readings:
        return None, 0.0, 0.0

    current_ih = _calc_ih(readings[-1])
    first_ih = _calc_ih(readings[0])
    delta_ih = 0.0
    if current_ih is not None and first_ih is not None:
        delta_ih = current_ih - first_ih
    delta_p = (
        float(readings[-1].get('active_power_kw') or 0.0)
        - float(readings[0].get('active_power_kw') or 0.0)
    )

    return current_ih, delta_ih, delta_p


def _without_boards_above(culprits: set[int], parents: dict[int, Optional[int]]) -> set[int]:
    """Drop every meter that has another culprit below it."""
    boards = set()
    for meter_id in culprits:
        parent = parents.get(meter_id)
        while parent is not None and parent not in boards:
            boards.add(parent)
            parent = parents.get(parent)
    return culprits - boards


async def _run_cycle(
    pool: Pool,
    thd_threshold: float,
    correlation_window_sec: int,
    culprits: dict[int, set[int]] | None = None,
) -> dict[int, MeterHarmonicStatus]:
    """
    Execute one EnergyGuard analysis cycle. Returns new statuses.
    culprits (root id -> culprit ids) carries the culprits of active alarms between cycles.
    """
    if culprits is None:
        culprits = {}
    repo = MeterRepository(pool)
    now = datetime.now(timezone.utc)
    new_statuses: dict[int, MeterHarmonicStatus] = {}

    root_meters = await repo.get_root_meters()
    if not root_meters:
        return new_statuses

    for root in root_meters:
        latest = await repo.get_latest_harmonic_reading(root.id)
        if latest is None:
            continue

        thd_u_avg = _calc_thd_voltage_avg(latest)
        if thd_u_avg is None:
            continue

        is_alarmed = thd_u_avg > thd_threshold
        root_ih = _calc_ih(latest)

        new_statuses[root.id] = MeterHarmonicStatus(
            meter_id=root.id,
            thd_voltage_avg=round(thd_u_avg, 2),
            harmonic_current_a=round(root_ih, 2) if root_ih is not None else None,
            is_root_alarmed=is_alarmed,
            is_culprit=False,
            last_updated=now,
        )

        if not is_alarmed:
            culprits.pop(root.id, None)
            continue

        descendant_ids = await repo.get_descendant_meter_ids(root.id)
        if not descendant_ids:
            continue

        window_data = await repo.get_harmonic_window(descendant_ids, correlation_window_sec)

        analysis = {
            meter_id: _analyze_window(readings) for meter_id, readings in window_data.items()
        }
        found = culprits.get(root.id, set()) & set(descendant_ids)
        found |= {
            meter_id for meter_id, (current_ih, delta_ih, delta_p) in analysis.items()
            if current_ih is not None and delta_ih > 0 and delta_p > CULPRIT_DELTA_P_KW
        }
        parents = {node.id: node.parent_meter_id for node in await repo.get_meter_tree()}
        culprits[root.id] = _without_boards_above(found, parents)

        for meter_id, (current_ih, _, _) in analysis.items():
            if current_ih is None:
                continue

            new_statuses[meter_id] = MeterHarmonicStatus(
                meter_id=meter_id,
                thd_voltage_avg=0.0,
                harmonic_current_a=round(current_ih, 2),
                is_root_alarmed=False,
                is_culprit=meter_id in culprits[root.id],
                last_updated=now,
            )

    return new_statuses


async def energy_guard_loop(pool: Pool) -> None:
    """Main EnergyGuard monitoring loop. Runs every 30 seconds."""
    logger.info("energy_guard_starting", interval_seconds=LOOP_INTERVAL_SECONDS)
    settings_repo = SettingsRepository(pool)
    state = EnergyGuardState.get()
    culprits: dict[int, set[int]] = {}

    while True:
        try:
            eg_settings = await settings_repo.get_energy_guard_settings()
            thd_threshold = eg_settings['thd_alarm_threshold_pct']
            correlation_window_sec = eg_settings['energy_guard_correlation_window_sec']

            new_statuses = await _run_cycle(
                pool, thd_threshold, correlation_window_sec, culprits
            )
            state.update_all(new_statuses)

            alarmed_roots = sum(1 for s in new_statuses.values() if s.is_root_alarmed)
            culprit_count = sum(1 for s in new_statuses.values() if s.is_culprit)

            if alarmed_roots > 0:
                logger.info(
                    "energy_guard_alarm_active",
                    alarmed_roots=alarmed_roots,
                    culprits=culprit_count,
                )

        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.error("energy_guard_loop_error", error=str(e), exc_info=True)

        await asyncio.sleep(LOOP_INTERVAL_SECONDS)
