import asyncio
import asyncpg
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.config import settings

async def init_groups_db():
    print("🔌 Łączenie z bazą danych...")
    conn = await asyncpg.connect(settings.database.dsn)

    print("🛠️ Tworzenie tabel grup...")
    
    # Tabela definicji grup
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS meter_groups (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL UNIQUE,
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
    """)
    
    # Tabela łącząca (Many-to-Many)
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS meter_group_members (
            group_id INT REFERENCES meter_groups(id) ON DELETE CASCADE,
            meter_id INT REFERENCES meters_config(id) ON DELETE CASCADE,
            PRIMARY KEY (group_id, meter_id)
        );
    """)

    print("✅ Tabele grup gotowe.")
    await conn.close()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(init_groups_db())
