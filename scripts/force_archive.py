import asyncio
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.database.connection import get_pool
from src.database.repository import EventRepository, MeasurementRepository, MeterRepository
from src.loops.archiver import process_meter_archive
from src.notifications.dispatcher import NotificationDispatcher, wait_for_deliveries

async def force_archive():
    pool = await get_pool()
    meter_repo = MeterRepository(pool)
    measurement_repo = MeasurementRepository(pool)
    event_repo = EventRepository(pool)
    dispatcher = NotificationDispatcher(pool)
    
    meters = await meter_repo.get_active_meters()
    print(f"Znaleziono {len(meters)} aktywnych liczników.")
    
    # Używamy czasu 12:00:00 jako punktu końcowego kwadransa
    timestamp = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    
    for meter in meters:
        print(f"Archiwizacja dla: {meter.name}...")
        success = await process_meter_archive(meter, timestamp, measurement_repo, event_repo, dispatcher)
        print(f"Status: {'Sukces' if success else 'Błąd'}")

    await wait_for_deliveries()

if __name__ == "__main__":
    asyncio.run(force_archive())
