import asyncio
import random
import math
from datetime import datetime, timedelta, timezone
import asyncpg
import sys

import os

# Parametry bazy danych z env lub domyślne dla Docker
DB_USER = os.getenv("DATABASE_USER", "energy")
DB_PASS = os.getenv("DATABASE_PASSWORD", "energy_secret")
DB_NAME = os.getenv("DATABASE_NAME", "energy_monitor")
DB_HOST = os.getenv("DATABASE_HOST", "timescaledb")
DB_PORT = os.getenv("DATABASE_PORT", "5432")

DB_DSN = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

METERS_TO_CREATE = [
    {"name": "PROD-LINE-B", "ip": "10.0.0.2", "loc": "Hala B", "limit": 200.0, "type": "SHIFT_WORK"},
    {"name": "SERVER-ROOM", "ip": "10.0.0.3", "loc": "IT Main", "limit": 50.0, "type": "CONSTANT"},
    {"name": "OFFICE-MAIN", "ip": "10.0.0.4", "loc": "Biuro", "limit": 40.0, "type": "OFFICE"},
    {"name": "OUTDOOR-LIGHTS", "ip": "10.0.0.5", "loc": "Parking", "limit": 15.0, "type": "NIGHT_ONLY"},
    {"name": "EV-CHARGERS", "ip": "10.0.0.6", "loc": "Parking", "limit": 100.0, "type": "SPIKY"},
]

HISTORY_DAYS = 7

def get_power_for_profile(profile_type, hour):
    """Zwraca moc (kW) w zależności od typu profilu i godziny."""
    noise = random.uniform(0.9, 1.1) # +/- 10% szumu
    
    if profile_type == "SHIFT_WORK":
        # Dwie zmiany: 6:00 - 22:00
        if 6 <= hour < 22:
            base = 120.0 + (random.random() * 20) # 120-140 kW
        else:
            base = 15.0 # Standby
        return base * noise

    elif profile_type == "CONSTANT":
        # Serwery: stałe obciążenie
        return 35.0 * noise

    elif profile_type == "OFFICE":
        # Biuro: 8:00 - 17:00
        if 8 <= hour < 17:
            # Krzywa dzwonowa
            peak = math.sin((hour - 8) * math.pi / 9) 
            return (5.0 + (25.0 * peak)) * noise
        return 2.0 * noise # Standby

    elif profile_type == "NIGHT_ONLY":
        # Oświetlenie: 20:00 - 6:00
        if hour >= 20 or hour < 6:
            return 12.0 * noise
        return 0.0

    elif profile_type == "SPIKY":
        # Ładowarki: losowe piki
        if 7 <= hour < 19:
            if random.random() > 0.7: # 30% szans na ładowanie
                return random.uniform(20.0, 80.0)
        return 0.0
    
    return 10.0

async def seed_multiple():
    print("🔌 Łączenie z bazą...")
    conn = await asyncpg.connect(DB_DSN)

    print(f"🚀 Tworzenie {len(METERS_TO_CREATE)} liczników demo...")
    
    end_time = datetime.now(timezone.utc)
    end_time = end_time.replace(minute=end_time.minute // 15 * 15, second=0, microsecond=0)
    start_time = end_time - timedelta(days=HISTORY_DAYS)
    
    total_records = 0

    for m in METERS_TO_CREATE:
        # 1. Utwórz licznik
        meter_id = await conn.fetchval("SELECT id FROM meters_config WHERE name = $1", m["name"])
        
        if not meter_id:
            meter_id = await conn.fetchval("""
                INSERT INTO meters_config (ip_address, name, location, contracted_power_kw, is_active)
                VALUES ($1, $2, $3, $4, TRUE)
                RETURNING id
            """, m["ip"], m["name"], m["loc"], m["limit"])
            print(f"   [+] Utworzono: {m['name']} (ID: {meter_id})")
        else:
            print(f"   [.] Aktualizacja: {m['name']} (ID: {meter_id}) - czyszczenie starych danych...")
            await conn.execute("DELETE FROM measurements WHERE meter_id = $1 AND time > NOW() - INTERVAL '8 days'", meter_id)

        # 2. Generuj dane
        records_measurements = []
        records_power = []
        current_energy = random.uniform(5000, 50000) # Losowy stan licznika początkowego
        
        # 96 interwałów na dobę (24h * 4)
        for i in range(HISTORY_DAYS * 96 + 1):
            t = start_time + timedelta(minutes=15 * i)
            hour = t.hour + (t.minute / 60)
            
            base_power = get_power_for_profile(m["type"], hour)
            
            # Energia (kWh) = Moc (kW) * 0.25h
            energy_delta = base_power * 0.25
            current_energy += energy_delta
            
            records_measurements.append((
                t,
                meter_id,
                current_energy,
                current_energy * 0.1,
                current_energy * 0.05,
                base_power
            ))

            # Generuj odczyty chwilowe co 2 minuty wewnątrz tego okna (dla realizmu szczytów)
            for sub_min in range(0, 15, 2):
                p_time = t + timedelta(minutes=sub_min)
                # Moc chwilowa z większym szumem (piki)
                instant_power = base_power * random.uniform(0.85, 1.25)
                records_power.append((p_time, meter_id, instant_power))
        
        # 3. Zapisz pomiary
        await conn.executemany("""
            INSERT INTO measurements (time, meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh, reactive_energy_cap_kvarh, avg_power_15min_kw)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (time, meter_id) DO UPDATE SET
                active_energy_import_kwh = EXCLUDED.active_energy_import_kwh,
                avg_power_15min_kw = EXCLUDED.avg_power_15min_kw
        """, records_measurements)

        # 4. Zapisz odczyty chwilowe
        await conn.executemany("""
            INSERT INTO power_readings (time, meter_id, active_power_kw)
            VALUES ($1, $2, $3)
            ON CONFLICT (time, meter_id) DO UPDATE SET active_power_kw = EXCLUDED.active_power_kw
        """, records_power)
        
        total_records += len(records_measurements) + len(records_power)

    print(f"\n✅ Sukces! Wstawiono łącznie {total_records} pomiarów dla {len(METERS_TO_CREATE)} liczników.")
    await conn.close()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(seed_multiple())
