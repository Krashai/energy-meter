"""Databases created before 2026-02-09 deleted power readings after 24 hours,
because the change to 30 days was made only in init.sql."""

from pathlib import Path

import pytest

MIGRATION = (Path(__file__).resolve().parents[2]
             / "db/migrations/005_power_readings_retention_30_days.sql")


@pytest.mark.parametrize("before, after", [
    ("24 hours", "30 days"),
    ("30 days", "30 days"),
    ("90 days", "90 days"),  # never shortened: that would delete data
    (None, None),
])
async def test_migration_keeps_power_readings_at_least_30_days(test_db_pool, before, after):
    async with test_db_pool.acquire() as conn:
        transaction = conn.transaction()
        await transaction.start()
        try:
            await conn.execute("SELECT remove_retention_policy('power_readings')")
            if before:
                await conn.execute(
                    f"SELECT add_retention_policy('power_readings', INTERVAL '{before}')")
            await conn.execute(MIGRATION.read_text())
            limits = dict(await conn.fetch(
                "SELECT hypertable_name::text, config->>'drop_after'"
                " FROM timescaledb_information.jobs WHERE proc_name = 'policy_retention'"))
            assert limits.pop("power_readings", None) == after
            assert limits == {"measurements": "5 years"}
        finally:
            await transaction.rollback()
