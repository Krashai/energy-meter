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
        """
        Get all active meter configurations.

        Returns:
            List of active MeterConfig objects
        """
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
        """
        Get all meter configurations, including inactive ones.

        Returns:
            List of all MeterConfig objects
        """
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
        """
        Add a new meter to the configuration from a Pydantic model.
        
        Returns:
            The newly created MeterConfig object
        """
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
        """
        Delete a meter by its ID.
        
        Returns:
            True if a meter was deleted, False otherwise.
        """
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
        """
        Save instantaneous power reading for Power Guard.
        
        Args:
            reading: PowerReading to save
        """
        query = """
            INSERT INTO power_readings (time, meter_id, active_power_kw)
            VALUES ($1, $2, $3)
        """
        async with self.pool.acquire() as conn:
            await conn.execute(
                query,
                reading.timestamp,
                reading.meter_id,
                reading.active_power_kw
            )
    
    async def save_measurement(self, measurement: Measurement) -> None:
        """
        Save 15-minute measurement for billing/archiving.
        
        Args:
            measurement: Measurement to save
        """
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
            await conn.execute(
                query,
                measurement.time,
                measurement.meter_id,
                measurement.active_energy_import_kwh,
                measurement.reactive_energy_ind_kvarh,
                measurement.reactive_energy_cap_kvarh,
                measurement.avg_power_15min_kw,
            )
        
        logger.debug(
            "measurement_saved",
            meter_id=measurement.meter_id,
            time=measurement.time.isoformat()
        )
    
    async def get_power_readings_in_window(
        self,
        meter_id: int,
        window_start: datetime,
        window_end: datetime,
    ) -> list[PowerReading]:
        """
        Get power readings within a time window.
        
        Used for calculating energy consumed in current 15-min billing window.
        """
        query = """
            SELECT time, meter_id, active_power_kw
            FROM power_readings
            WHERE meter_id = $1 AND time >= $2 AND time < $3
            ORDER BY time
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_id, window_start, window_end)
            return [
                PowerReading(
                    meter_id=row["meter_id"],
                    meter_name="",  # Not needed for calculations
                    timestamp=row["time"],
                    active_power_kw=row["active_power_kw"]
                )
                for row in rows
            ]
    
    async def calculate_energy_in_window(
        self,
        meter_id: int,
        window_start: datetime,
    ) -> float:
        """
        Calculate energy consumed since window start using trapezoidal integration.
        
        Returns:
            Energy in kWh
        """
        now = datetime.now(timezone.utc)
        readings = await self.get_power_readings_in_window(meter_id, window_start, now)
        
        if len(readings) < 2:
            # Not enough data, estimate based on last reading
            if readings:
                elapsed_hours = (now - window_start).total_seconds() / 3600
                return readings[-1].active_power_kw * elapsed_hours
            return 0.0
        
        # Trapezoidal integration for energy calculation
        total_energy = 0.0
        for i in range(1, len(readings)):
            prev = readings[i - 1]
            curr = readings[i]
            dt_hours = (curr.timestamp - prev.timestamp).total_seconds() / 3600
            avg_power = (prev.active_power_kw + curr.active_power_kw) / 2
            total_energy += avg_power * dt_hours
        
        # Add energy from last reading to now
        if readings:
            last = readings[-1]
            dt_hours = (now - last.timestamp).total_seconds() / 3600
            total_energy += last.active_power_kw * dt_hours
        
        return total_energy
    
    async def get_last_measurement(self, meter_id: int) -> Optional[Measurement]:
        """Get the most recent measurement for a meter."""
        query = """
            SELECT time, meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh,
                   reactive_energy_cap_kvarh, avg_power_15min_kw
            FROM measurements
            WHERE meter_id = $1
            ORDER BY time DESC
            LIMIT 1
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, meter_id)
            if row is None:
                return None
            return Measurement(
                time=row["time"],
                meter_id=row["meter_id"],
                active_energy_import_kwh=row["active_energy_import_kwh"],
                reactive_energy_ind_kvarh=row["reactive_energy_ind_kvarh"],
                reactive_energy_cap_kvarh=row["reactive_energy_cap_kvarh"],
                avg_power_15min_kw=row["avg_power_15min_kw"],
            )


class AlertRepository:
    """Repository for Power Guard alert operations."""
    
    def __init__(self, pool: Pool):
        self.pool = pool
    
    async def save_alert(self, alert: AlertEvent) -> int:
        """
        Save a new Power Guard alert.
        
        Returns:
            Alert ID
        """
        query = """
            INSERT INTO power_guard_alerts 
                (time, meter_id, meter_name, current_power_kw, forecast_energy_kwh,
                 contracted_limit_kw, time_remaining_seconds, alert_type,
                 notified_email, notified_telegram)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            RETURNING id
        """
        async with self.pool.acquire() as conn:
            alert_id = await conn.fetchval(
                query,
                alert.time,
                alert.meter_id,
                alert.meter_name,
                alert.current_power_kw,
                alert.forecast_energy_kwh,
                alert.contracted_limit_kw,
                alert.time_remaining_seconds,
                alert.alert_type.value,
                alert.notified_email,
                alert.notified_telegram,
            )
        
        logger.warning(
            "alert_saved",
            alert_id=alert_id,
            meter_name=alert.meter_name,
            alert_type=alert.alert_type.value,
            forecast_kwh=alert.forecast_energy_kwh
        )
        return alert_id
    
    async def update_notification_status(
        self,
        alert_id: int,
        notified_email: bool = False,
        notified_telegram: bool = False,
    ) -> None:
        """Update notification status for an alert."""
        query = """
            UPDATE power_guard_alerts
            SET notified_email = $2, notified_telegram = $3
            WHERE id = $1
        """
        async with self.pool.acquire() as conn:
            await conn.execute(query, alert_id, notified_email, notified_telegram)
    
    async def get_recent_alerts(
        self,
        limit: int = 100,
        unacknowledged_only: bool = False,
    ) -> list[AlertEvent]:
        """Get recent alerts."""
        query = """
            SELECT id, time, meter_id, meter_name, current_power_kw, forecast_energy_kwh,
                   contracted_limit_kw, time_remaining_seconds, alert_type,
                   notified_email, notified_telegram, acknowledged
            FROM power_guard_alerts
            WHERE ($1 = FALSE OR acknowledged = FALSE)
            ORDER BY time DESC
            LIMIT $2
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, unacknowledged_only, limit)
            return [
                AlertEvent(
                    id=row["id"],
                    time=row["time"],
                    meter_id=row["meter_id"],
                    meter_name=row["meter_name"],
                    current_power_kw=row["current_power_kw"],
                    forecast_energy_kwh=row["forecast_energy_kwh"],
                    contracted_limit_kw=row["contracted_limit_kw"],
                    time_remaining_seconds=row["time_remaining_seconds"],
                    alert_type=AlertType(row["alert_type"]),
                    notified_email=row["notified_email"],
                    notified_telegram=row["notified_telegram"],
                    acknowledged=row["acknowledged"],
                )
                for row in rows
            ]
    
    async def check_recent_alert_exists(
        self,
        meter_id: int,
        alert_type: AlertType,
        within_minutes: int = 5,
    ) -> bool:
        """
        Check if a similar alert was recently sent.
        
        Used to prevent alert flooding.
        """
        query = """
            SELECT EXISTS(
                SELECT 1 FROM power_guard_alerts
                WHERE meter_id = $1 
                  AND alert_type = $2
                  AND time > NOW() - INTERVAL '1 minute' * $3
            )
        """
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, meter_id, alert_type.value, within_minutes)


class SettingsRepository:
    """Repository for global application settings."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_settings(self) -> dict:
        """Get all settings as a dictionary."""
        query = "SELECT key, value FROM app_settings"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            settings = {row['key']: row['value'] for row in rows}
            
            return {
                "energy_price_kwh": float(settings.get("energy_price_kwh", 0.65)),
                "currency": settings.get("currency", "PLN")
            }

    async def update_price(self, price: float) -> None:
        """Update energy price."""
        query = """
            INSERT INTO app_settings (key, value, updated_at)
            VALUES ('energy_price_kwh', $1, NOW())
            ON CONFLICT (key) DO UPDATE 
            SET value = EXCLUDED.value, updated_at = NOW()
        """
        async with self.pool.acquire() as conn:
            await conn.execute(query, str(price))


class GroupRepository:
    """Repository for managing meter groups."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_all_groups(self) -> list[dict]:
        """Get all groups with their member IDs."""
        query = """
            SELECT g.id, g.name, array_agg(gm.meter_id) as meter_ids
            FROM meter_groups g
            LEFT JOIN meter_group_members gm ON g.id = gm.group_id
            GROUP BY g.id, g.name
            ORDER BY g.name
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [
                {
                    "id": row["id"], 
                    "name": row["name"], 
                    "meter_ids": row["meter_ids"] if row["meter_ids"] and row["meter_ids"][0] is not None else []
                }
                for row in rows
            ]

    async def create_group(self, name: str, meter_ids: list[int]) -> dict:
        """Create a new group and assign members."""
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                # Create group
                group_id = await conn.fetchval(
                    "INSERT INTO meter_groups (name) VALUES ($1) RETURNING id", name
                )
                
                # Assign members
                if meter_ids:
                    await conn.executemany(
                        "INSERT INTO meter_group_members (group_id, meter_id) VALUES ($1, $2)",
                        [(group_id, mid) for mid in meter_ids]
                    )
                
                return {
                    "id": group_id, 
                    "name": name, 
                    "meter_ids": meter_ids
                }

    async def delete_group(self, group_id: int) -> bool:
        """Delete a group."""
        query = "DELETE FROM meter_groups WHERE id = $1"
        async with self.pool.acquire() as conn:
            result = await conn.execute(query, group_id)
            return int(result.split(" ")[-1]) > 0


class UserRepository:
    """Repository for user management operations."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_user_by_username(self, username: str) -> Optional[UserInDB]:
        """Get a user by their username."""
        query = """
            SELECT id, username, hashed_password, full_name, role, is_active, created_at, last_login
            FROM users
            WHERE username = $1
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, username)
            if row is None:
                return None
            return UserInDB.model_validate(dict(row))

    async def update_last_login(self, user_id: int) -> None:
        """Update the last login timestamp for a user."""
        query = "UPDATE users SET last_login = NOW() WHERE id = $1"
        async with self.pool.acquire() as conn:
            await conn.execute(query, user_id)

    async def get_all_users(self) -> list[User]:
        """Get all users (excluding hashes)."""
        query = """
            SELECT id, username, full_name, role, is_active, created_at, last_login
            FROM users
            ORDER BY username
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [User.model_validate(dict(row)) for row in rows]


class ReportRepository:
    """Repository for generating energy reports using TimescaleDB analytics."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def generate_report(
        self,
        meter_ids: list[int],
        date_from: datetime,
        date_to: datetime,
        granularity: str,
        rate: float
    ) -> dict:
        """
        Generate aggregated energy report for multiple meters.
        """
        if not meter_ids:
            return None

        # Convert string granularity to timedelta for asyncpg
        if granularity == "15m":
            interval = timedelta(minutes=15)
        elif granularity == "1h":
            interval = timedelta(hours=1)
        elif granularity == "1d":
            interval = timedelta(days=1)
        elif granularity == "1w":
            interval = timedelta(weeks=1)
        else:
            interval = timedelta(hours=1)

        # SQL Logic:
        # 1. 'per_meter_bucket': Calculate consumption for EACH meter in EACH bucket.
        #    This is critical because (MAX-MIN) must be done per meter to handle counter logic.
        # 2. Outer Select: Sum the consumptions from all meters in that bucket.
        
        query = """
            WITH per_meter_bucket AS (
                SELECT 
                    time_bucket($4, time) AS bucket,
                    meter_id,
                    MAX(active_energy_import_kwh) - MIN(active_energy_import_kwh) AS energy_kwh,
                    AVG(avg_power_15min_kw) AS avg_power,
                    MAX(avg_power_15min_kw) AS max_power
                FROM measurements
                WHERE meter_id = ANY($1::int[])
                  AND time >= $2 
                  AND time <= $3
                GROUP BY 1, 2
            )
            SELECT 
                bucket,
                SUM(energy_kwh) as total_energy_kwh,
                (SUM(energy_kwh) * $5) as total_cost_pln,
                SUM(avg_power) as total_avg_power,
                SUM(max_power) as total_max_power
            FROM per_meter_bucket
            GROUP BY 1
            ORDER BY bucket;
        """
        
        # Get names for display
        name_query = "SELECT name FROM meters_config WHERE id = ANY($1::int[])"
        
        # Total Energy Exact Calculation (Sum of (Max-Min) for each meter over the whole period)
        total_energy_query = """
            SELECT SUM(diff) FROM (
                SELECT MAX(active_energy_import_kwh) - MIN(active_energy_import_kwh) as diff
                FROM measurements
                WHERE meter_id = ANY($1::int[]) AND time >= $2 AND time <= $3
                GROUP BY meter_id
            ) as sub
        """

        async with self.pool.acquire() as conn:
            names = await conn.fetch(name_query, meter_ids)
            device_name = ", ".join([r["name"] for r in names])
            if len(names) > 3:
                 device_name = f"{len(names)} Devices ({names[0]['name']}...)"
            
            rows = await conn.fetch(query, meter_ids, date_from, date_to, interval, rate)
            precise_total_energy = await conn.fetchval(total_energy_query, meter_ids, date_from, date_to)
            precise_total_energy = precise_total_energy or 0.0

            data_points = []
            global_max_power = 0.0
            
            for row in rows:
                energy = row["total_energy_kwh"] or 0.0
                cost = row["total_cost_pln"] or 0.0
                max_p = row["total_max_power"] or 0.0
                
                if max_p > global_max_power:
                    global_max_power = max_p
                
                data_points.append({
                    "time": row["bucket"],
                    "active_energy_kwh": energy,
                    "cost_pln": cost,
                    "avg_power_kw": row["total_avg_power"],
                    "min_power_kw": 0, # Min power sum isn't very useful conceptually
                    "max_power_kw": max_p
                                })
                                
                            return {
                                "device_name": device_name,
                                "period_start": date_from,
                                "period_end": date_to,
                                "total_energy_kwh": precise_total_energy,
                                "total_cost_pln": precise_total_energy * rate,
                                "max_power_kw": global_max_power,
                                "data": data_points
                            }
                
                    async def get_raw_measurements_for_export(
                        self,
                        meter_ids: list[int],
                        date_from: datetime,
                        date_to: datetime,
                    ) -> list[dict]:
                        """
                        Fetch data for CSV export. 
                        Uses 15-minute buckets to match the standard reporting granularity.
                        """
                        query = """
                            SELECT 
                                time_bucket('15 minutes', m.time) AS time,
                                mc.name AS meter_name,
                                MAX(m.active_energy_import_kwh) - MIN(m.active_energy_import_kwh) AS energy_kwh,
                                AVG(m.avg_power_15min_kw) AS avg_power,
                                MAX(m.avg_power_15min_kw) AS max_power
                            FROM measurements m
                            JOIN meters_config mc ON m.meter_id = mc.id
                            WHERE m.meter_id = ANY(                ::int[])
                              AND m.time >= $2 
                              AND m.time <= $3
                            GROUP BY 1, 2
                            ORDER BY 1 DESC, 2;
                        """
                        async with self.pool.acquire() as conn:
                            rows = await conn.fetch(query, meter_ids, date_from, date_to)
                            return [dict(row) for row in rows]
                