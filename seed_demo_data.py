import asyncio
import random
import math
from datetime import datetime, timedelta, timezone
import asyncpg
import sys
import os

# Dodaj katalog projektu do sys.path, aby móc zaimportować konfigurację
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.config import settings

async def seed_data():
    print(f"🔌 Łączenie z bazą danych ({settings.database.host})...")
    try:
        conn = await asyncpg.connect(settings.database.dsn)
    except Exception as e:
        print(f"❌ Błąd połączenia z {settings.database.dsn}: {e}")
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
        print(f"   ℹ️ Licznik już istnieje (ID: {meter_id}). Generowanie nowych danych bez usuwania starych...")

    # 2. Generowanie danych (Ostatnie 24h - Pętla Długa)
    print("📊 Generowanie profilu energetycznego (15m)...")
    
    # Zaokrąglamy do pełnego kwadransa w dół
    now_utc = datetime.now(timezone.utc)
    end_time_long = now_utc.replace(minute=now_utc.minute // 15 * 15, second=0, microsecond=0)
    start_time_long = end_time_long - timedelta(hours=24)
    
    records_long = []
    current_energy_total = 12345.0 
    
    for i in range(96 + 1):
        timestamp = start_time_long + timedelta(minutes=15 * i)
        if timestamp > now_utc:
            break
            
        hour = timestamp.hour + (timestamp.minute / 60)
        
        if 6 <= hour <= 22:
            factor = math.sin((hour - 6) * math.pi / 16) 
            power = 20.0 + (80.0 * factor) 
        else:
            power = 10.0
            
        noise = random.uniform(0.85, 1.15)
        avg_power = power * noise
        energy_increment = avg_power * 0.25
        current_energy_total += energy_increment
        
        records_long.append((
            timestamp,
            meter_id,
            current_energy_total,
            current_energy_total * 0.1,
            current_energy_total * 0.02,
            avg_power
        ))

    # 3. Generowanie danych (Ostatnia godzina - Pętla Krótka 20s)
    print("🚀 Generowanie danych wysokiej częstotliwości (20s)...")
    records_short = []
    end_time_short = datetime.now(timezone.utc)
    start_time_short = end_time_short - timedelta(hours=1)
    
    for i in range(181): # 60 min * 3 odczyty/min = 180 punktów
        ts = start_time_short + timedelta(seconds=20 * i)
        if ts > end_time_short:
            break
        
        # Symulacja parametrów
        p_total = 40.0 + random.uniform(-5, 5)
        v_base = 230.0 + random.uniform(-2, 2)
        v1, v2, v3 = v_base + random.uniform(-1, 1), v_base + random.uniform(-1, 1), v_base + random.uniform(-1, 1)
        
        records_short.append((
            ts, meter_id, p_total,
            v1, v2, v3, # V L-N
            v1*1.732, v2*1.732, v3*1.732, # V L-L
            (p_total * 1000 / 3 / v1) * 1.1, (p_total * 1000 / 3 / v2) * 0.9, (p_total * 1000 / 3 / v3) * 1.0, # I
            p_total/3, p_total/3, p_total/3, # P fazowe
            p_total*0.1, p_total*0.1, p_total*0.1, p_total*0.3, # Q
            p_total*0.4, p_total*0.4, p_total*0.4, p_total*1.2, # S
            0.95, 0.94, 0.96, 0.95, # PF
            50.0 + random.uniform(-0.02, 0.02), # Freq
            v_base * 1.732, v_base, (p_total * 1000 / 3 / v_base), # Avg
            0.5, 1.2, # Asymmetry
            1.2, 1.3, 1.1, # THD V
            2.5, 3.1, 2.8  # THD I
        ))

    # 4. Wstawianie danych
    print(f"💾 Zapisywanie {len(records_long)} rekordów długich...")
    await conn.executemany("""
        INSERT INTO measurements (time, meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh, reactive_energy_cap_kvarh, avg_power_15min_kw)
        VALUES ($1, $2, $3, $4, $5, $6)
        ON CONFLICT (time, meter_id) DO UPDATE SET
            active_energy_import_kwh = EXCLUDED.active_energy_import_kwh,
            avg_power_15min_kw = EXCLUDED.avg_power_15min_kw
    """, records_long)

    print(f"💾 Zapisywanie {len(records_short)} rekordów krótkich...")
    await conn.executemany("""
        INSERT INTO power_readings (
            time, meter_id, active_power_kw,
            voltage_l1_n, voltage_l2_n, voltage_l3_n,
            voltage_l1_l2, voltage_l2_l3, voltage_l3_l1,
            current_l1, current_l2, current_l3,
            active_power_l1_kw, active_power_l2_kw, active_power_l3_kw,
            reactive_power_l1_kvar, reactive_power_l2_kvar, reactive_power_l3_kvar, reactive_power_total_kvar,
            apparent_power_l1_kva, apparent_power_l2_kva, apparent_power_l3_kva, apparent_power_total_kva,
            power_factor_l1, power_factor_l2, power_factor_l3, power_factor_total,
            frequency_hz,
            voltage_avg_ll, voltage_avg_ln, current_avg,
            voltage_asymmetry, current_asymmetry,
            thd_voltage_l1, thd_voltage_l2, thd_voltage_l3,
            thd_current_l1, thd_current_l2, thd_current_l3
        ) VALUES (
            $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15,
            $16, $17, $18, $19, $20, $21, $22, $23, $24, $25, $26, $27, $28,
            $29, $30, $31, $32, $33, $34, $35, $36, $37, $38, $39
        )
        ON CONFLICT (time, meter_id) DO NOTHING
    """, records_short)
    
    print("✅ Gotowe! Wszystkie dane testowe (15m i 20s) zostały załadowane.")
    print(f"👉 ID Licznika do wyboru w aplikacji: {meter_name}")
    
    await conn.close()

if __name__ == "__main__":
    # Fix dla Windows selector loop policy
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    asyncio.run(seed_data())
