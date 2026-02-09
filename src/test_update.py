
import asyncio
from src.database.connection import get_pool
from src.database.repository import MeterRepository
from src.models import MeterUpdate

async def test_update():
    pool = await get_pool()
    try:
        repo = MeterRepository(pool)
        # Test update of meter 20 (LP609)
        update_data = MeterUpdate(location="Hala 4 - Zmieniona")
        updated = await repo.update_meter(20, update_data)
        if updated and updated.location == "Hala 4 - Zmieniona":
            print(f"TEST_UPDATE_SUCCESS: {updated.name} -> {updated.location}")
        else:
            print("TEST_UPDATE_FAILED")
            
        # Revert change for consistency
        await repo.update_meter(20, MeterUpdate(location="Hala 4"))
    finally:
        await pool.close()

if __name__ == "__main__":
    asyncio.run(test_update())
