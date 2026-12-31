"""
Sprawdza na zapisanych odczytach, jak dokładna jest prognoza strażnika mocy.

Dla każdego kwadransa z ostatnich 30 dni liczy prognozę tak, jak zrobiłaby to aplikacja
w 3., 5., 8., 10. i 13. minucie, i porównuje ją ze średnią mocą z licznika energii.
Tylko czyta: połączenie z bazą jest otwarte w trybie, który odrzuca każdy zapis.

    docker exec energy_monitor_app python scripts/forecast_accuracy.py          # liczniki główne
    docker exec energy_monitor_app python scripts/forecast_accuracy.py 3 7      # wybrane id

Działa też bez aktualizacji aplikacji:

    docker exec -i energy_monitor_app python - < scripts/forecast_accuracy.py
"""

import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone

import asyncpg

sys.path.insert(0, os.getcwd())

from src.config import settings
from src.loops.power_guard import calculate_forecast

DAYS = 30
MINUTES = (3, 5, 8, 10, 13)
QUARTER = timedelta(minutes=15)
MAX_GAP = timedelta(minutes=2)  # kwadrans z dłuższą przerwą w odczytach jest pomijany
HIGH_LOAD = 0.5  # część mocy umownej, od której kwadrans liczy się jako „duży pobór"

COUNTERS = """
    SELECT previous_time AS start, (kwh - previous_kwh) * 4 AS kw
    FROM (SELECT time, active_energy_import_kwh AS kwh,
                 LAG(time) OVER w AS previous_time,
                 LAG(active_energy_import_kwh) OVER w AS previous_kwh
          FROM measurements
          WHERE meter_id = $1 AND time >= $2 AND time <= $3
            AND time = time_bucket('15 minutes', time)
          WINDOW w AS (ORDER BY time)) r
    WHERE time - previous_time = INTERVAL '15 minutes' AND kwh >= previous_kwh
"""
READINGS = """
    SELECT time, active_power_kw FROM power_readings
    WHERE meter_id = $1 AND time >= $2 AND time < $3 ORDER BY time
"""


def forecasts(start: datetime, readings: list) -> dict[int, float] | None:
    """Prognoza średniej mocy (kW) w kolejnych minutach albo None, gdy brakuje odczytów."""
    times = [start, *(r["time"] for r in readings), start + QUARTER]
    if any(b - a > MAX_GAP for a, b in zip(times, times[1:])):
        return None
    result = {}
    used, last_time, last_kw = 0.0, start, readings[0]["active_power_kw"]
    position = 0
    for minute in MINUTES:
        now = start + timedelta(minutes=minute)
        while position < len(readings) and readings[position]["time"] <= now:
            time, kw = readings[position]["time"], readings[position]["active_power_kw"]
            used += (last_kw + kw) / 2 * (time - last_time).total_seconds() / 3600
            last_time, last_kw = time, kw
            position += 1
        so_far = used + last_kw * (now - last_time).total_seconds() / 3600
        result[minute] = calculate_forecast(last_kw, so_far, (15 - minute) * 60) * 4
    return result


def percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def number(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def print_errors(title: str, results: list, limit: float) -> None:
    print(f"\n  {title} (kwadransów: {len(results)})")
    if not results:
        return
    print("    minuta   połowa prognoz myli się    95% prognoz myli się")
    print("             najwyżej o                 najwyżej o")
    for minute in MINUTES:
        errors = [abs(forecast[minute] - actual) for actual, forecast in results]
        half, most = percentile(errors, 0.5), percentile(errors, 0.95)
        columns = [f"{number(e)} kW ({number(e / limit * 100)}%)" for e in (half, most)]
        print(f"    {minute:>4}     {columns[0]:<26} {columns[1]}")


async def check_meter(conn: asyncpg.Connection, meter: asyncpg.Record, now: datetime) -> None:
    limit = float(meter["contracted_power_kw"])
    print(f"\n{meter['name']} (id {meter['id']}), moc umowna {number(limit)} kW")
    results, skipped, readings_count = [], 0, 0
    day = now - timedelta(days=DAYS)
    day = day.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    while day < now:  # po jednej dobie, żeby nie wczytywać całego miesiąca naraz
        end = day + timedelta(days=1)
        by_quarter: dict[datetime, list] = {}
        for r in await conn.fetch(READINGS, meter["id"], day, end):
            time = r["time"]
            start = time.replace(minute=time.minute // 15 * 15, second=0, microsecond=0)
            by_quarter.setdefault(start, []).append(r)
            readings_count += 1
        for row in await conn.fetch(COUNTERS, meter["id"], day, end):
            readings = by_quarter.get(row["start"])
            forecast = forecasts(row["start"], readings) if readings else None
            if forecast is None:
                skipped += 1
            else:
                results.append((row["kw"], forecast))
        day = end

    if not results:
        print("  Brak kwadransów z kompletem odczytów, nie ma czego porównać.")
        print(f"  W bazie z tego okresu: kwadransów z licznika energii {skipped}, "
              f"odczytów mocy {readings_count}.")
        return
    print_errors("Wszystkie kwadranse", results, limit)
    print_errors(f"Tylko duży pobór, od {HIGH_LOAD:.0%} mocy umownej",
                 [r for r in results if r[0] >= HIGH_LOAD * limit], limit)
    print("\n  Procenty to część mocy umownej. Pominięte przez braki w odczytach:", skipped)

    over = sum(actual > limit for actual, _ in results)
    print(f"  Przekroczenia mocy umownej: {over}")
    for minute in MINUTES:
        predicted = sum(a > limit and f[minute] > limit for a, f in results)
        false = sum(a <= limit and f[minute] > limit for a, f in results)
        print(f"    w {minute:>2}. minucie: przewidziane {predicted} z {over}, fałszywe zapowiedzi {false}")


async def main() -> None:
    try:
        ids = [int(a) for a in sys.argv[1:]]
    except ValueError:
        sys.exit("Podaj same numery id liczników, na przykład: forecast_accuracy.py 3 7")
    conn = await asyncpg.connect(
        settings.database.dsn, server_settings={"default_transaction_read_only": "on"})
    try:
        meters = await conn.fetch(
            "SELECT id, name, contracted_power_kw FROM meters_config "
            "WHERE CASE WHEN cardinality($1::int[]) > 0 THEN id = ANY($1::int[]) "
            "ELSE is_active AND parent_meter_id IS NULL END ORDER BY name", ids)
        if not meters:
            sys.exit("Nie ma takich liczników.")
        print(f"Dokładność prognozy strażnika mocy z ostatnich {DAYS} dni")
        for meter in meters:
            await check_meter(conn, meter, datetime.now(timezone.utc))
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
