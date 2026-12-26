import asyncio
import asyncpg
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.config import settings

async def init_settings_db():
    print("🔌 Łączenie z bazą danych...")
    try:
        conn = await asyncpg.connect(settings.database.dsn)
    except Exception as e:
        print(f"❌ Błąd połączenia: {e}")
        return

    print("🛠️ Tworzenie tabeli 'app_settings'...")
    
    # Tabela klucz-wartość
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS app_settings (
            key VARCHAR(50) PRIMARY KEY,
            value VARCHAR(255) NOT NULL,
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
    """)
    
    # Wstawienie domyślnej stawki, jeśli nie istnieje
    # Domyślnie: 0.65 PLN
    await conn.execute("""
        INSERT INTO app_settings (key, value)
        VALUES ('energy_price_kwh', '0.65')
        ON CONFLICT (key) DO NOTHING;
    """)
    
    await conn.execute("""
        INSERT INTO app_settings (key, value)
        VALUES ('currency', 'PLN')
        ON CONFLICT (key) DO NOTHING;
    """)

    print("✅ Tabela ustawień gotowa.")
    await conn.close()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(init_settings_db())
