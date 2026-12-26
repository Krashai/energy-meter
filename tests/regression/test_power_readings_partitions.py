"""Hourly partitions (720 for 30 days) made every query over raw readings spend its time on
planning."""

from datetime import timedelta
from pathlib import Path

MIGRATION = Path(__file__).resolve().parents[2] / "db/migrations/003_power_readings_daily_chunks.sql"
INTERVAL = ("SELECT time_interval FROM timescaledb_information.dimensions "
            "WHERE hypertable_name = 'power_readings'")


async def test_new_and_migrated_databases_use_daily_partitions(test_db_pool):
    assert await test_db_pool.fetchval(INTERVAL) == timedelta(days=1)
    await test_db_pool.execute("SELECT set_chunk_time_interval('power_readings', INTERVAL '1 hour')")
    await test_db_pool.execute(MIGRATION.read_text())
    assert await test_db_pool.fetchval(INTERVAL) == timedelta(days=1)
