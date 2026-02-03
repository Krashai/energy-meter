import asyncio
import random
import math
from datetime import datetime, timedelta, timezone
import asyncpg
import sys

# Konfiguracja połączenia
DB_DSN = "postgresql://energy:energy_secret_2024@localhost:5432/energy_monitor"

async def seed_data():
    print("🔌 Łączenie z bazą danych...")
    try:
        conn = await asyncpg.connect(DB_DSN)
    except Exception as e:
        print(f"❌ Błąd połączenia: {e}")
        return

    meter_name = "DEMO-FACTORY-01"
    meter_ip = "10.0.0.1"

    # 1. Sprawdź czy licznik istnieje, jeśli nie - utwórz
    print(f"🔨 Konfiguracja licznika: {meter_name}...")
    meter_id = await conn.fetchval("SELECT id FROM meters_config WHERE name = $1", meter_name)
    
    if not meter_id:
        meter_id = await conn.fetchval("""
            INSERT INTO meters_config (ip_address, name, location, contracted_power_kw, is_active)
            VALUES ($1, $2, 'Hala Główna (Demo)', 150.0, TRUE)
            RETURNING id
        """, meter_ip, meter_name)
        print(f"   ✅ Utworzono nowy licznik (ID: {meter_id})")
    else:
        print(f"   ℹ️ Licznik już istnieje (ID: {meter_id}). Usuwanie starych pomiarów z ostatnich 48h...")
        await conn.execute("DELETE FROM measurements WHERE meter_id = $1 AND time > NOW() - INTERVAL '2 days'", meter_id)

    # 2. Generowanie danych (Ostatnie 24h)
    print("📊 Generowanie profilu energetycznego...")
    
    end_time = datetime.now(timezone.utc)
    # Zaokrąglamy do pełnego kwadransa w dół
    end_time = end_time.replace(minute=end_time.minute // 15 * 15, second=0, microsecond=0)
    start_time = end_time - timedelta(hours=24)
    
    records = []
    # Startujemy licznik energii od losowej wartości
    current_energy_total = 12345.0 
    
    # Pętla po 15-minutowych interwałach (4 * 24 = 96 punktów)
    intervals = 96
    
    for i in range(intervals + 1):
        timestamp = start_time + timedelta(minutes=15 * i)
        
        # Symulacja profilu dobowego (Sinusoida + Szum)
        hour = timestamp.hour + (timestamp.minute / 60)
        
        # Base load (noc) = 10-15 kW
        # Peak load (dzień 8-16) = do 100 kW
        
        if 6 <= hour <= 22:
            # Dzień: Sinusoida symulująca zmianę
            factor = math.sin((hour - 6) * math.pi / 16) # 0 to 1 to 0
            power = 20.0 + (80.0 * factor) # 20kW do 100kW
        else:
            # Noc
            power = 10.0
            
        # Dodajemy losowy szum +/- 15%
        noise = random.uniform(0.85, 1.15)
        avg_power = power * noise
        
        # Obliczamy zużycie energii w tym kwadransie
        # E = P * t (t = 0.25h)
        energy_increment = avg_power * 0.25
        current_energy_total += energy_increment
        
        records.append((
            timestamp,
            meter_id,
            current_energy_total,
            current_energy_total * 0.1, # Fikcyjna energia indukcyjna
            current_energy_total * 0.02, # Fikcyjna energia pojemnościowa
            avg_power
        ))

    # 3. Wstawianie danych (Batch insert)
    print(f"💾 Zapisywanie {len(records)} rekordów do bazy...")
    await conn.executemany("""
        INSERT INTO measurements (time, meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh, reactive_energy_cap_kvarh, avg_power_15min_kw)
        VALUES ($1, $2, $3, $4, $5, $6)
        ON CONFLICT (time, meter_id) DO UPDATE SET
            active_energy_import_kwh = EXCLUDED.active_energy_import_kwh,
            avg_power_15min_kw = EXCLUDED.avg_power_15min_kw
    """, records)
    
    print("✅ Gotowe! Dane testowe zostały załadowane.")
    print(f"👉 ID Licznika do wyboru w aplikacji: {meter_name}")
    
    await conn.close()

if __name__ == "__main__":
    # Fix dla Windows selector loop policy
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    asyncio.run(seed_data())
