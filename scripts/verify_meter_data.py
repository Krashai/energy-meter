import asyncio
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.modbus.client import ModbusClient
from src.models import MeterConfig

async def verify_meter():
    ip = "10.10.0.150"
    print(f"--- Weryfikacja danych PAC3200 na {ip} ---")
    
    meter = MeterConfig(
        id=999,
        ip_address=ip,
        name="Verification Meter",
        contracted_power_kw=100.0,
        modbus_unit_id=1,
        modbus_port=502
    )
    
    client = ModbusClient(meter)
    
    try:
        async with client.connection():
            print("Połączono. Odczytuję pełny profil (Blok 1-74)...")
            reading = await client.read_power_reading_full()
            
            print("\n--- POMIARY BIEŻĄCE ---")
            print(f"Moc czynna całkowita: {reading.active_power_kw:.3f} kW")
            print(f"Częstotliwość:        {reading.frequency_hz:.2f} Hz")
            print(f"Napięcia L-N:         L1: {reading.voltage_l1_n:.1f}V, L2: {reading.voltage_l2_n:.1f}V, L3: {reading.voltage_l3_n:.1f}V")
            print(f"Prądy:                L1: {reading.current_l1:.2f}A, L2: {reading.current_l2:.2f}A, L3: {reading.current_l3:.2f}A")
            print(f"Współczynnik mocy:    {reading.power_factor_total:.3f}")
            
            print("\n--- JAKOŚĆ ENERGII ---")
            print(f"THD Napięcia:         L1: {reading.thd_voltage_l1:.2f}%, L2: {reading.thd_voltage_l2:.2f}%, L3: {reading.thd_voltage_l3:.2f}%")
            print(f"THD Prądu:            L1: {reading.thd_current_l1:.2f}%, L2: {reading.thd_current_l2:.2f}%, L3: {reading.thd_current_l3:.2f}%")
            print(f"Asymetria:            U: {reading.voltage_asymmetry:.2f}%, I: {reading.current_asymmetry:.2f}%")
            
            # Prosta walidacja wiarygodności
            credible = True
            if not (45 < reading.frequency_hz < 55):
                print("\n⚠️ OSTRZEŻENIE: Częstotliwość poza zakresem 45-55Hz!")
                credible = False
            if any(v is None or v < 180 or v > 260 for v in [reading.voltage_l1_n, reading.voltage_l2_n, reading.voltage_l3_n]):
                print("\n⚠️ OSTRZEŻENIE: Napięcie poza zakresem 180-260V lub brak odczytu!")
                credible = False
            
            if credible:
                print("\n✅ DANE WYGLĄDAJĄ NA WIARYGODNE.")
            else:
                print("\n❌ DANE MOGĄ BYĆ BŁĘDNE (sprawdź adresację lub podłączenie).")

    except Exception as e:
        print(f"\nBŁĄD komunikacji: {e}")

if __name__ == "__main__":
    asyncio.run(verify_meter())
