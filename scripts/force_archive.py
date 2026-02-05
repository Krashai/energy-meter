import asyncio
from datetime import datetime, timezone
from src.database.connection import get_pool
from src.database.repository import MeterRepository, MeasurementRepository
from src.loops.archiver import process_meter_archive

async def force_archive():
    pool = await get_pool()
    meter_repo = MeterRepository(pool)
    measurement_repo = MeasurementRepository(pool)
    
    meters = await meter_repo.get_active_meters()
    print(f"Znaleziono {len(meters)} aktywnych liczników.")
    
    # Używamy czasu 12:00:00 jako punktu końcowego kwadransa
    timestamp = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    
    for meter in meters:
        print(f"Archiwizacja dla: {meter.name}...")
        success = await process_meter_archive(meter, timestamp, measurement_repo)
        print(f"Status: {'Sukces' if success else 'Błąd'}")

if __name__ == "__main__":
    asyncio.run(force_archive())
