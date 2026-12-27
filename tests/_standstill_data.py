"""Shared helper: meters with 15-minute counters made from a power profile in local time."""

from datetime import datetime, timedelta, timezone
from typing import Callable

from src.standstill import PLANT_TZ

QUARTER = timedelta(minutes=15)


def plant_power(local: datetime, rest: float = 40, work: float = 300) -> float:
    """Work from Monday 6:00 to Friday 22:00, rest otherwise."""
    hour, day = local.hour, local.weekday()
    working = (day == 0 and hour >= 6) or day in (1, 2, 3) or (day == 4 and hour < 22)
    return work if working else rest


def hourly(start: datetime, end: datetime, power: Callable[[datetime], float]) -> dict[datetime, float]:
    values, t = {}, start.astimezone(timezone.utc)
    while t < end:
        values[t] = power(t.astimezone(PLANT_TZ))
        t += timedelta(hours=1)
    return values


async def add_meter(admin_client, name: str, ip: str, parent: int | None = None) -> int:
    response = await admin_client.post("/meters", json={
        "name": name, "ip_address": ip, "contracted_power_kw": 500, "parent_meter_id": parent,
    })
    assert response.status_code == 201, response.text
    return response.json()["id"]


async def add_power(
    pool, meter_id: int, start: datetime, end: datetime,
    power: Callable[[datetime], float], counter: float = 1000,
    lost: tuple[datetime, datetime] | None = None,
) -> None:
    """Readings from start to end, without those taken within `lost` (the counter runs on)."""
    rows, t = [(start, meter_id, counter)], start
    while t < end:
        counter += power(t.astimezone(PLANT_TZ)) / 4
        t += QUARTER
        if not (lost and lost[0] < t < lost[1]):
            rows.append((t, meter_id, counter))
    await pool.copy_records_to_table(
        "measurements", records=rows, columns=["time", "meter_id", "active_energy_import_kwh"])


async def remove(pool) -> None:
    await pool.execute("DELETE FROM meters_config")
    await pool.execute("DELETE FROM app_settings WHERE key LIKE 'standstill%'")
