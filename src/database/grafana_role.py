"""Database role for Grafana: read-only, without access to user accounts."""

import os

from asyncpg import Pool

from src.logging_config import get_logger

logger = get_logger(__name__)

ROLE = "grafana_reader"
READABLE = (
    "meters_config", "measurements", "power_readings", "power_guard_alerts", "system_events",
    "meter_groups", "meter_group_members", "app_settings",
    "v_live_status", "v_daily_energy_cost", "v_15min_power_profile", "v_recent_alerts",
)


async def ensure_grafana_role(pool: Pool) -> None:
    """
    Create the role, or bring an existing one up to date, with GRAFANA_DB_PASSWORD.

    Done at every start rather than in a migration, because SQL files cannot read .env.
    Grafana must not stop the monitoring, so problems are only logged.
    """
    password = os.getenv("GRAFANA_DB_PASSWORD", "")
    if not password:
        logger.warning("grafana_role_skipped", reason="GRAFANA_DB_PASSWORD is not set")
        return
    try:
        async with pool.acquire() as conn, conn.transaction():
            if not await conn.fetchval("SELECT 1 FROM pg_roles WHERE rolname = $1", ROLE):
                await conn.execute(f"CREATE ROLE {ROLE}")
            # ALTER ROLE takes no parameters, so the server quotes the password
            await conn.execute(await conn.fetchval(
                f"SELECT format('ALTER ROLE {ROLE} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
                "PASSWORD %L', $1::text)", password))
            await conn.execute(f"GRANT USAGE ON SCHEMA public TO {ROLE}")
            await conn.execute(f"GRANT SELECT ON {', '.join(READABLE)} TO {ROLE}")
        logger.info("grafana_role_ready", role=ROLE)
    except Exception as e:
        logger.error("grafana_role_failed", role=ROLE, error=str(e))
