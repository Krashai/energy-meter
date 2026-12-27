"""Databases created before 2026-02-09 deleted 15-minute measurements after 2 years,
because the change to 5 years was made only in init.sql."""

from pathlib import Path

import pytest

MIGRATION = (Path(__file__).resolve().parents[2]
             / "db/migrations/004_measurements_retention_5_years.sql")


@pytest.mark.parametrize("before, after", [
    ("2 years", "5 years"),
    ("5 years", "5 years"),
    ("10 years", "10 years"),  # never shortened: that would delete data
    (None, None),
])
async def test_migration_keeps_measurements_at_least_5_years(test_db_pool, before, after):
    async with test_db_pool.acquire() as conn:
        transaction = conn.transaction()
        await transaction.start()
        try:
            await conn.execute("SELECT remove_retention_policy('measurements')")
            if before:
                await conn.execute(
                    f"SELECT add_retention_policy('measurements', INTERVAL '{before}')")
            await conn.execute(MIGRATION.read_text())
            limits = dict(await conn.fetch(
                "SELECT hypertable_name::text, config->>'drop_after'"
                " FROM timescaledb_information.jobs WHERE proc_name = 'policy_retention'"))
            assert limits.pop("measurements", None) == after
            assert limits == {"power_readings": "30 days"}
        finally:
            await transaction.rollback()
