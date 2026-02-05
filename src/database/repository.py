"""
Database repositories for Energy Monitor.

Provides data access layer for meters, measurements, and alerts.
"""

from datetime import datetime, timezone, timedelta
from typing import Optional

import asyncpg
from asyncpg import Pool

from src.logging_config import get_logger
from src.models import (
    MeterConfig,
    MeterCreate,
    Measurement,
    PowerReading,
    EnergyReading,
    AlertEvent,
    AlertType,
    User,
    UserInDB,
)

logger = get_logger(__name__)


class MeterRepository:
    """Repository for meter configuration operations."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_active_meters(self) -> list[MeterConfig]:
        """Get all active meter configurations."""
        query = """
            SELECT id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                   modbus_unit_id, modbus_port, is_active
            FROM meters_config
            WHERE is_active = TRUE
            ORDER BY name
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [MeterConfig.model_validate(dict(row)) for row in rows]

    async def get_all_meters(self) -> list[MeterConfig]:
        """Get all meter configurations, including inactive ones."""
        query = """
            SELECT id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                   modbus_unit_id, modbus_port, is_active
            FROM meters_config
            ORDER BY name
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [MeterConfig.model_validate(dict(row)) for row in rows]

    async def get_meter_by_id(self, meter_id: int) -> Optional[MeterConfig]:
        """Get a specific meter by ID."""
        query = """
            SELECT id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                   modbus_unit_id, modbus_port, is_active
            FROM meters_config
            WHERE id = $1
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, meter_id)
            if row is None:
                return None
            return MeterConfig.model_validate(dict(row))

    async def add_meter(self, meter_data: MeterCreate) -> MeterConfig:
        """Add a new meter to the configuration."""
        query = """
            INSERT INTO meters_config 
                (ip_address, name, location, contracted_power_kw, modbus_unit_id, modbus_port, is_active)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING id, HOST(ip_address) as ip_address, name, location, contracted_power_kw, 
                      modbus_unit_id, modbus_port, is_active
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                meter_data.ip_address,
                meter_data.name,
                meter_data.location,
                meter_data.contracted_power_kw,
                meter_data.modbus_unit_id,
                meter_data.modbus_port,
                meter_data.is_active,
            )
            logger.info("meter_added", meter_id=row["id"], name=row["name"], ip=row["ip_address"])
            return MeterConfig.model_validate(dict(row))

    async def delete_meter(self, meter_id: int) -> bool:
        """Delete a meter by its ID."""
        query = "DELETE FROM meters_config WHERE id = $1"
        async with self.pool.acquire() as conn:
            result = await conn.execute(query, meter_id)
            deleted_count = int(result.split(" ")[-1])
            if deleted_count > 0:
                logger.info("meter_deleted", meter_id=meter_id)
            return deleted_count > 0


class MeasurementRepository:
    """Repository for measurement and power reading operations."""
    
    def __init__(self, pool: Pool):
        self.pool = pool
    
    async def save_power_reading(self, reading: PowerReading) -> None:
        """Save instantaneous power reading."""
        query = "INSERT INTO power_readings (time, meter_id, active_power_kw) VALUES ($1, $2, $3)"
        async with self.pool.acquire() as conn:
            await conn.execute(query, reading.timestamp, reading.meter_id, reading.active_power_kw)
    
    async def save_measurement(self, m: Measurement) -> None:
        """Save 15-minute measurement."""
        query = """
            INSERT INTO measurements 
                (time, meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh,
                 reactive_energy_cap_kvarh, avg_power_15min_kw)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (time, meter_id) DO UPDATE SET
                active_energy_import_kwh = EXCLUDED.active_energy_import_kwh,
                reactive_energy_ind_kvarh = EXCLUDED.reactive_energy_ind_kvarh,
                reactive_energy_cap_kvarh = EXCLUDED.reactive_energy_cap_kvarh,
                avg_power_15min_kw = EXCLUDED.avg_power_15min_kw
        """
        async with self.pool.acquire() as conn:
            await conn.execute(query, m.time, m.meter_id, m.active_energy_import_kwh, 
                               m.reactive_energy_ind_kvarh, m.reactive_energy_cap_kvarh, m.avg_power_15min_kw)
    
    async def get_power_readings_in_window(self, meter_id: int, start: datetime, end: datetime) -> list[PowerReading]:
        query = "SELECT time, meter_id, active_power_kw FROM power_readings WHERE meter_id = $1 AND time >= $2 AND time < $3 ORDER BY time"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_id, start, end)
            return [PowerReading(meter_id=r["meter_id"], meter_name="", timestamp=r["time"], active_power_kw=r["active_power_kw"]) for r in rows]
    
    async def calculate_energy_in_window(self, meter_id: int, window_start: datetime) -> float:
        now = datetime.now(timezone.utc)
        readings = await self.get_power_readings_in_window(meter_id, window_start, now)
        if not readings: return 0.0
        if len(readings) < 2:
            return readings[-1].active_power_kw * (now - window_start).total_seconds() / 3600
        
        total_energy = 0.0
        for i in range(1, len(readings)):
            dt = (readings[i].timestamp - readings[i-1].timestamp).total_seconds() / 3600
            total_energy += (readings[i].active_power_kw + readings[i-1].active_power_kw) / 2 * dt
        total_energy += readings[-1].active_power_kw * (now - readings[-1].timestamp).total_seconds() / 3600
        return total_energy

    async def get_last_measurement(self, meter_id: int) -> Optional[Measurement]:
        query = "SELECT * FROM measurements WHERE meter_id = $1 ORDER BY time DESC LIMIT 1"
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, meter_id)
            return Measurement.model_validate(dict(row)) if row else None


class AlertRepository:
    """Repository for Power Guard alert operations."""
    
    def __init__(self, pool: Pool):
        self.pool = pool
    
    async def save_alert(self, alert: AlertEvent) -> int:
        query = """
            INSERT INTO power_guard_alerts 
                (time, meter_id, meter_name, current_power_kw, forecast_energy_kwh, contracted_limit_kw, 
                 time_remaining_seconds, alert_type, notified_email, notified_telegram)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10) RETURNING id
        """
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, alert.time, alert.meter_id, alert.meter_name, alert.current_power_kw,
                                       alert.forecast_energy_kwh, alert.contracted_limit_kw, alert.time_remaining_seconds,
                                       alert.alert_type.value, alert.notified_email, alert.notified_telegram)
    
    async def update_notification_status(self, alert_id: int, email: bool = False, telegram: bool = False) -> None:
        query = "UPDATE power_guard_alerts SET notified_email = $2, notified_telegram = $3 WHERE id = $1"
        async with self.pool.acquire() as conn:
            await conn.execute(query, alert_id, email, telegram)
    
    async def check_recent_alert_exists(self, meter_id: int, alert_type: AlertType, minutes: int = 5) -> bool:
        query = "SELECT EXISTS(SELECT 1 FROM power_guard_alerts WHERE meter_id = $1 AND alert_type = $2 AND time > NOW() - INTERVAL '1 minute' * $3)"
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, meter_id, alert_type.value, minutes)


class SettingsRepository:
    """Repository for global application settings."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_settings(self) -> dict:
        query = "SELECT key, value FROM app_settings"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            settings = {row['key']: row['value'] for row in rows}
            return {"energy_price_kwh": float(settings.get("energy_price_kwh", 0.65)), "currency": settings.get("currency", "PLN")}

    async def update_price(self, price: float) -> None:
        query = "INSERT INTO app_settings (key, value, updated_at) VALUES ('energy_price_kwh', $1, NOW()) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW()"
        async with self.pool.acquire() as conn:
            await conn.execute(query, str(price))


class GroupRepository:
    """Repository for managing meter groups."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_all_groups(self) -> list[dict]:
        query = "SELECT g.id, g.name, array_agg(gm.meter_id) as meter_ids FROM meter_groups g LEFT JOIN meter_group_members gm ON g.id = gm.group_id GROUP BY g.id, g.name ORDER BY g.name"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [{"id": r["id"], "name": r["name"], "meter_ids": r["meter_ids"] if r["meter_ids"] and r["meter_ids"][0] is not None else []} for r in rows]

    async def create_group(self, name: str, meter_ids: list[int]) -> dict:
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                group_id = await conn.fetchval("INSERT INTO meter_groups (name) VALUES ($1) RETURNING id", name)
                if meter_ids:
                    await conn.executemany("INSERT INTO meter_group_members (group_id, meter_id) VALUES ($1, $2)", [(group_id, mid) for mid in meter_ids])
                return {"id": group_id, "name": name, "meter_ids": meter_ids}

    async def delete_group(self, group_id: int) -> bool:
        query = "DELETE FROM meter_groups WHERE id = $1"
        async with self.pool.acquire() as conn:
            result = await conn.execute(query, group_id)
            return int(result.split(" ")[-1]) > 0


class UserRepository:
    """Repository for user management operations."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_user_by_username(self, username: str) -> Optional[UserInDB]:
        query = "SELECT id, username, hashed_password, full_name, role, is_active, created_at, last_login FROM users WHERE username = $1"
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, username)
            return UserInDB.model_validate(dict(row)) if row else None

    async def update_last_login(self, user_id: int) -> None:
        query = "UPDATE users SET last_login = NOW() WHERE id = $1"
        async with self.pool.acquire() as conn:
            await conn.execute(query, user_id)


class ReportRepository:
    """Repository for generating energy reports."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def generate_report(self, meter_ids: list[int], date_from: datetime, date_to: datetime, granularity: str, rate: float) -> dict:
        if not meter_ids: return None
        intervals = {
            "15m": timedelta(minutes=15), 
            "1h": timedelta(hours=1), 
            "1d": timedelta(days=1), 
            "1w": timedelta(weeks=1)
        }
        interval = intervals.get(granularity, timedelta(hours=1))

        # New robust query: Calculate per-meter deltas first, then aggregate.
        query = """
            WITH per_meter_buckets AS (
                SELECT 
                    time_bucket($4::interval, time) AS bucket,
                    meter_id,
                    MAX(active_energy_import_kwh) AS energy_val,
                    AVG(avg_power_15min_kw) AS avg_p,
                    MAX(avg_power_15min_kw) AS max_p
                FROM measurements 
                WHERE meter_id = ANY($1::int[]) 
                  AND time >= ($2::timestamptz - interval '1 hour') 
                  AND time <= $3::timestamptz 
                GROUP BY 1, 2
            ),
            per_meter_deltas AS (
                SELECT 
                    bucket,
                    meter_id,
                    energy_val - LAG(energy_val) OVER (PARTITION BY meter_id ORDER BY bucket) AS delta_kwh,
                    avg_p,
                    max_p
                FROM per_meter_buckets
            ),
            aggregated_buckets AS (
                SELECT 
                    bucket,
                    SUM(delta_kwh) AS total_energy_kwh
                FROM per_meter_deltas
                WHERE bucket >= $2::timestamptz
                GROUP BY 1
            )
            SELECT *, 
                   -- Calculate average power: energy / (interval in seconds / 3600)
                   total_energy_kwh / (EXTRACT(EPOCH FROM $4::interval) / 3600.0) AS calculated_avg_power_kw
            FROM aggregated_buckets ORDER BY bucket;
        """
        
        async with self.pool.acquire() as conn:
            names = await conn.fetch("SELECT name FROM meters_config WHERE id = ANY($1::int[])", meter_ids)
            device_name = ", ".join([r["name"] for r in names])
            rows = await conn.fetch(query, meter_ids, date_from, date_to, interval)
            
            data_points = []
            global_max = 0.0
            total_e = 0.0
            for r in rows:
                e = r["total_energy_kwh"] if r["total_energy_kwh"] is not None else 0.0
                if e < 0: e = 0.0 # Handle counter resets
                total_e += e
                
                # Use calculated average power for consistency
                avg_p = r["calculated_avg_power_kw"] or 0.0
                if avg_p > global_max: global_max = avg_p
                
                data_points.append({
                    "time": r["bucket"], 
                    "active_energy_kwh": round(e, 3), 
                    "cost_pln": round(e * rate, 2), 
                    "avg_power_kw": round(avg_p, 2), 
                    "max_power_kw": round(avg_p, 2) # In aggregated report, we use calculated avg as a reliable baseline
                })
                
            return {"device_name": device_name, "period_start": date_from, "period_end": date_to,
                    "total_energy_kwh": round(total_e, 2), "total_cost_pln": round(total_e * rate, 2), 
                    "max_power_kw": round(global_max, 2), "data": data_points}

    async def get_raw_measurements_for_export(self, meter_ids: list[int], date_from: datetime, date_to: datetime) -> list[dict]:
        query = """
            SELECT time_bucket('15 minutes', m.time) AS time, mc.name AS meter_name,
                MAX(m.active_energy_import_kwh) - MIN(m.active_energy_import_kwh) AS energy_kwh,
                AVG(m.avg_power_15min_kw) AS avg_power, MAX(m.avg_power_15min_kw) AS max_power
            FROM measurements m JOIN meters_config mc ON m.meter_id = mc.id
            WHERE m.meter_id = ANY($1::int[]) AND m.time >= $2 AND m.time <= $3
            GROUP BY 1, 2 ORDER BY 1 DESC, 2;
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_ids, date_from, date_to)
            return [dict(row) for row in rows]