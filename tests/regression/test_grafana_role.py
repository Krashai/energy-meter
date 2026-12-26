"""Grafana used the application's superuser account, so any Grafana user could change or
delete all data and read password hashes."""

import asyncpg
import pytest

from src.config import settings
from src.database.grafana_role import READABLE, ROLE, ensure_grafana_role


async def connect(pool, password):
    return await asyncpg.connect(
        host=settings.database.host, port=settings.database.port, user=ROLE, password=password,
        database=await pool.fetchval("SELECT current_database()"))


async def test_role_can_only_read_and_not_the_users(admin_client, test_db_pool, monkeypatch):
    previous = await test_db_pool.fetchval("SELECT rolpassword FROM pg_authid WHERE rolname = $1", ROLE)
    meter = (await admin_client.post("/meters", json={
        "name": "g", "ip_address": "10.9.18.1", "contracted_power_kw": 10})).json()["id"]
    await test_db_pool.execute(
        "INSERT INTO power_readings (time, meter_id, active_power_kw) VALUES (NOW(), $1, 5)", meter)
    try:
        # the second start changes the password; quotes must not break out of the SQL
        for password in ("first", "it's \"new\"; --"):
            monkeypatch.setenv("GRAFANA_DB_PASSWORD", password)
            await ensure_grafana_role(test_db_pool)
        with pytest.raises(asyncpg.InvalidPasswordError):
            await connect(test_db_pool, "first")
        conn = await connect(test_db_pool, "it's \"new\"; --")
        try:
            for relation in READABLE:
                await conn.fetch(f"SELECT * FROM {relation} LIMIT 1")
            assert await conn.fetchval("SELECT COUNT(*) FROM power_readings") >= 1
            for forbidden in ("SELECT * FROM users", "CREATE TABLE x (id INT)",
                              "DELETE FROM meters_config", "UPDATE app_settings SET value = '1'"):
                with pytest.raises(asyncpg.InsufficientPrivilegeError):
                    await conn.execute(forbidden)
        finally:
            await conn.close()
    finally:
        await admin_client.delete(f"/meters/{meter}")
        if previous:  # the role is shared by the whole server: give a running Grafana its own back
            await test_db_pool.execute(f"ALTER ROLE {ROLE} PASSWORD '{previous}'")


async def test_monitoring_starts_without_the_password(test_db_pool, monkeypatch):
    monkeypatch.delenv("GRAFANA_DB_PASSWORD", raising=False)
    await ensure_grafana_role(test_db_pool)
