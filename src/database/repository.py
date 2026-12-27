"""
Database repositories for Energy Monitor.

Provides data access layer for meters, measurements, and alerts.
"""

import json
from datetime import datetime, timedelta, timezone

from asyncpg import Pool

from src.logging_config import get_logger
from src.models import (
    AlertEvent,
    AlertType,
    Measurement,
    MeterConfig,
    MeterCreate,
    MeterUpdate,
    PowerReading,
    SystemEvent,
    SystemEventType,
    TopologyLiveEvent,
    TopologyNode,
    UserInDB,
)

logger = get_logger(__name__)


# A meter silent for longer is not live: its last reading must not pass for the current one.
# The bound also keeps the database from searching 30 days of readings for a silent meter.
LIVE_READING_MAX_AGE = timedelta(minutes=2)


class MeterRepository:
    """Repository for meter configuration operations."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_active_meters(self) -> list[MeterConfig]:
        """Get all active meter configurations."""
        query = """
            SELECT id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                   modbus_unit_id, modbus_port, is_active, last_seen, last_error, parent_meter_id
            FROM meters_config
            WHERE is_active = TRUE
            ORDER BY (location IS NULL OR location = ''), LOWER(location), LOWER(name)
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [MeterConfig.model_validate(dict(row)) for row in rows]

    async def get_all_meters(self) -> list[MeterConfig]:
        """Get all meter configurations, including inactive ones."""
        query = """
            SELECT id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                   modbus_unit_id, modbus_port, is_active, last_seen, last_error, parent_meter_id
            FROM meters_config
            ORDER BY (location IS NULL OR location = ''), LOWER(location), LOWER(name)
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [MeterConfig.model_validate(dict(row)) for row in rows]

    async def get_meter_by_id(self, meter_id: int) -> MeterConfig | None:
        """Get a specific meter by ID."""
        query = """
            SELECT id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                   modbus_unit_id, modbus_port, is_active, last_seen, last_error, parent_meter_id
            FROM meters_config
            WHERE id = $1
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, meter_id)
            if row is None:
                return None
            return MeterConfig.model_validate(dict(row))

    async def update_meter_status(self, meter_id: int, last_error: str | None = None) -> None:
        """Update last_seen and last_error for a meter."""
        if last_error:
            query = "UPDATE meters_config SET last_error = $2 WHERE id = $1"
            async with self.pool.acquire() as conn:
                await conn.execute(query, meter_id, last_error)
        else:
            query = "UPDATE meters_config SET last_seen = NOW(), last_error = NULL WHERE id = $1"
            async with self.pool.acquire() as conn:
                await conn.execute(query, meter_id)

    async def add_meter(self, meter_data: MeterCreate) -> MeterConfig:
        """Add a new meter to the configuration."""
        query = """
            INSERT INTO meters_config
                (ip_address, name, location, contracted_power_kw,
                 modbus_unit_id, modbus_port, is_active, parent_meter_id)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            RETURNING id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                      modbus_unit_id, modbus_port, is_active, parent_meter_id
        """
        async with self.pool.acquire() as conn:
            # Validate inside the transaction: NUMERIC(10,2) may round the limit to 0.00,
            # and a stored row that fails validation breaks every later read of the list.
            async with conn.transaction():
                row = await conn.fetchrow(
                    query,
                    meter_data.ip_address,
                    meter_data.name,
                    meter_data.location,
                    meter_data.contracted_power_kw,
                    meter_data.modbus_unit_id,
                    meter_data.modbus_port,
                    meter_data.is_active,
                    meter_data.parent_meter_id,
                )
                meter = MeterConfig.model_validate(dict(row))
            logger.info("meter_added", meter_id=meter.id, name=meter.name, ip=meter.ip_address)
            return meter

    # Columns allowed to be updated via update_meter. Any key outside this
    # set is silently dropped — defense-in-depth against accidental exposure
    # if the Pydantic schema ever widens or an attacker crafts extra fields.
    _UPDATABLE_METER_COLUMNS = frozenset({
        "name",
        "ip_address",
        "location",
        "contracted_power_kw",
        "modbus_unit_id",
        "modbus_port",
        "is_active",
        "parent_meter_id",
    })

    async def _check_hierarchy_cycle(self, conn, meter_id: int, proposed_parent_id: int) -> bool:
        """Return True if setting proposed_parent_id as parent of meter_id would create a cycle."""
        # Walk up the ancestor chain of proposed_parent_id; if we reach meter_id, it's a cycle.
        query = """
            WITH RECURSIVE ancestors AS (
                SELECT id, parent_meter_id FROM meters_config WHERE id = $1
                UNION ALL
                SELECT mc.id, mc.parent_meter_id
                FROM meters_config mc
                JOIN ancestors a ON mc.id = a.parent_meter_id
            )
            SELECT 1 FROM ancestors WHERE id = $2 LIMIT 1
        """
        result = await conn.fetchval(query, proposed_parent_id, meter_id)
        return result is not None

    async def update_meter(self, meter_id: int, meter_data: 'MeterUpdate') -> MeterConfig | None:
        """Update an existing meter configuration."""
        current = await self.get_meter_by_id(meter_id)
        if not current:
            return None

        raw_data = meter_data.model_dump(exclude_unset=True)
        update_data = {
            k: v for k, v in raw_data.items() if k in self._UPDATABLE_METER_COLUMNS
        }
        if not update_data:
            return current

        # Validate parent_meter_id eagerly (before acquiring connection)
        if "parent_meter_id" in update_data and update_data["parent_meter_id"] is not None:
            if update_data["parent_meter_id"] == meter_id:
                raise ValueError("A meter cannot be its own parent")

        fields = []
        values = []
        for i, (key, value) in enumerate(update_data.items(), start=1):
            if not (key in self._UPDATABLE_METER_COLUMNS and key.replace("_", "").isalpha()):
                raise ValueError(f"Unsafe column name rejected: {key!r}")
            fields.append(f"{key} = ${i}")
            values.append(value)

        values.append(meter_id)
        update_query = f"""
            UPDATE meters_config
            SET {", ".join(fields)}
            WHERE id = ${len(values)}
            RETURNING id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                      modbus_unit_id, modbus_port, is_active, parent_meter_id
        """

        async with self.pool.acquire() as conn:
            async with conn.transaction(isolation="serializable"):
                # Cycle check and update run atomically on the same connection
                if "parent_meter_id" in update_data and update_data["parent_meter_id"] is not None:
                    if await self._check_hierarchy_cycle(conn, meter_id, update_data["parent_meter_id"]):
                        raise ValueError("Cycle detected in meter hierarchy")

                row = await conn.fetchrow(update_query, *values)
                if row:
                    logger.info(
                        "meter_updated", meter_id=meter_id, updated_fields=list(update_data.keys())
                    )
                    return MeterConfig.model_validate(dict(row))
                return None

    async def delete_meter(self, meter_id: int) -> bool:
        """Delete a meter by its ID."""
        query = "DELETE FROM meters_config WHERE id = $1"
        async with self.pool.acquire() as conn:
            result = await conn.execute(query, meter_id)
            deleted_count = int(result.split(" ")[-1])
            if deleted_count > 0:
                logger.info("meter_deleted", meter_id=meter_id)
            return deleted_count > 0

    async def get_meter_tree(self) -> list[TopologyNode]:
        """Return all meters as a flat list for frontend tree construction."""
        query = """
            SELECT id, name, location, contracted_power_kw, parent_meter_id
            FROM meters_config
            WHERE is_active = TRUE
            ORDER BY parent_meter_id NULLS FIRST, LOWER(name)
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [TopologyNode.model_validate(dict(row)) for row in rows]

    async def get_root_meters(self) -> list[MeterConfig]:
        """Get active topology root meters (no parent_meter_id = one per substation)."""
        query = """
            SELECT id, HOST(ip_address) as ip_address, name, location, contracted_power_kw,
                   modbus_unit_id, modbus_port, is_active, last_seen, last_error, parent_meter_id
            FROM meters_config
            WHERE is_active = TRUE AND parent_meter_id IS NULL
            ORDER BY name
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            return [MeterConfig.model_validate(dict(row)) for row in rows]

    async def get_descendant_meter_ids(self, root_id: int) -> list[int]:
        """Return IDs of all active descendant meters via recursive CTE."""
        query = """
            WITH RECURSIVE descendants AS (
                SELECT id FROM meters_config
                WHERE parent_meter_id = $1 AND is_active = TRUE
                UNION ALL
                SELECT mc.id FROM meters_config mc
                INNER JOIN descendants d ON mc.parent_meter_id = d.id
                WHERE mc.is_active = TRUE
            )
            SELECT id FROM descendants
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, root_id)
            return [r['id'] for r in rows]

    async def get_latest_harmonic_reading(self, meter_id: int) -> dict | None:
        """Return the current THD and current data for a meter, or None when it is silent."""
        query = """
            SELECT active_power_kw,
                   current_avg, current_l1, current_l2, current_l3,
                   thd_voltage_l1, thd_voltage_l2, thd_voltage_l3,
                   thd_current_l1, thd_current_l2, thd_current_l3
            FROM power_readings
            WHERE meter_id = $1 AND time > $2
            ORDER BY time DESC
            LIMIT 1
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                query, meter_id, datetime.now(timezone.utc) - LIVE_READING_MAX_AGE
            )
            return dict(row) if row else None

    async def get_harmonic_window(
        self, meter_ids: list[int], seconds: int
    ) -> dict[int, list[dict]]:
        """Return power readings within the last N seconds for the given meters, grouped by meter_id."""
        if not meter_ids:
            return {}
        window_start = datetime.now(timezone.utc) - timedelta(seconds=seconds)
        query = """
            SELECT meter_id, time, active_power_kw,
                   current_avg, current_l1, current_l2, current_l3,
                   thd_current_l1, thd_current_l2, thd_current_l3
            FROM power_readings
            WHERE meter_id = ANY($1) AND time >= $2
            ORDER BY meter_id, time ASC
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_ids, window_start)

        result: dict[int, list[dict]] = {}
        for row in rows:
            mid = row['meter_id']
            if mid not in result:
                result[mid] = []
            result[mid].append(dict(row))
        return result

    async def count_unassigned_meters(self) -> int:
        """Count active meters that have no parent (and are not themselves parents)."""
        query = """
            SELECT COUNT(*) FROM meters_config
            WHERE is_active = TRUE
              AND parent_meter_id IS NULL
              AND id NOT IN (
                  SELECT DISTINCT parent_meter_id FROM meters_config
                  WHERE parent_meter_id IS NOT NULL AND is_active = TRUE
              )
        """
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query) or 0

    async def get_topology_snapshot(self) -> list[TopologyLiveEvent]:
        """
        Return one live event per active meter with current power + current-hour energy.
        A silent meter has is_stale=True, no power and only the energy it did report.
        Single query across all meters to keep DB load constant regardless of meter count.
        current_hour_pct = current_hour_kwh / contracted_power_kw * 100
        (contracted_power_kw used as proxy for 1-hour energy budget)
        """
        now = datetime.now(timezone.utc)
        hour_start = now.replace(minute=0, second=0, microsecond=0)

        query = """
            SELECT
                mc.id AS meter_id,
                mc.contracted_power_kw,
                COALESCE(latest.active_power_kw, 0.0) AS power_kw,
                latest.active_power_kw IS NULL AS is_stale,
                latest.thd_voltage_l1,
                latest.thd_voltage_l2,
                latest.thd_voltage_l3,
                latest.thd_current_l1,
                latest.thd_current_l2,
                latest.thd_current_l3
            FROM meters_config mc
            LEFT JOIN LATERAL (
                SELECT active_power_kw,
                       thd_voltage_l1, thd_voltage_l2, thd_voltage_l3,
                       thd_current_l1, thd_current_l2, thd_current_l3
                FROM power_readings
                WHERE meter_id = mc.id AND time > $1
                ORDER BY time DESC
                LIMIT 1
            ) latest ON TRUE
            WHERE mc.is_active = TRUE
        """

        energy_query = """
            SELECT meter_id, active_power_kw, time
            FROM power_readings
            WHERE time >= $1 AND meter_id = ANY($2)
            ORDER BY meter_id, time
        """

        async with self.pool.acquire() as conn:
            meter_rows = await conn.fetch(query, now - LIVE_READING_MAX_AGE)
            if not meter_rows:
                return []

            meter_ids = [r["meter_id"] for r in meter_rows]
            energy_rows = await conn.fetch(energy_query, hour_start, meter_ids)

        # Group energy readings by meter_id for trapezoidal integration
        from collections import defaultdict
        readings_by_meter: dict[int, list] = defaultdict(list)
        for row in energy_rows:
            readings_by_meter[row["meter_id"]].append(row)

        events = []
        for row in meter_rows:
            mid = row["meter_id"]
            contracted = float(row["contracted_power_kw"])
            readings = readings_by_meter[mid]

            # Trapezoidal integration over current hour.
            # Leading segment (hour_start → first reading) uses first reading's power
            # to avoid silently dropping minutes before the first sample.
            kwh = 0.0
            if readings:
                dt_lead = (readings[0]["time"] - hour_start).total_seconds() / 3600
                kwh += float(readings[0]["active_power_kw"]) * dt_lead
                for i in range(1, len(readings)):
                    dt = (readings[i]["time"] - readings[i - 1]["time"]).total_seconds() / 3600
                    kwh += (float(readings[i]["active_power_kw"]) + float(readings[i - 1]["active_power_kw"])) / 2 * dt
                if not row["is_stale"]:
                    dt_tail = (now - readings[-1]["time"]).total_seconds() / 3600
                    kwh += float(readings[-1]["active_power_kw"]) * dt_tail

            pct = (kwh / contracted * 100) if contracted > 0 else 0.0

            events.append(TopologyLiveEvent(
                meter_id=mid,
                power_kw=float(row["power_kw"]),
                is_stale=row["is_stale"],
                current_hour_kwh=round(kwh, 3),
                current_hour_pct=round(pct, 1),
                thd_voltage_l1=row["thd_voltage_l1"],
                thd_voltage_l2=row["thd_voltage_l2"],
                thd_voltage_l3=row["thd_voltage_l3"],
                thd_current_l1=row["thd_current_l1"],
                thd_current_l2=row["thd_current_l2"],
                thd_current_l3=row["thd_current_l3"],
            ))
        return events


class MeasurementRepository:
    """Repository for measurement and power reading operations."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def save_power_reading(self, reading: PowerReading) -> None:
        """Save instantaneous power reading with full electrical profile."""
        query = """
            INSERT INTO power_readings (
                time, meter_id, active_power_kw,
                voltage_l1_n, voltage_l2_n, voltage_l3_n,
                voltage_l1_l2, voltage_l2_l3, voltage_l3_l1,
                current_l1, current_l2, current_l3,
                active_power_l1_kw, active_power_l2_kw, active_power_l3_kw,
                reactive_power_l1_kvar, reactive_power_l2_kvar,
                reactive_power_l3_kvar, reactive_power_total_kvar,
                apparent_power_l1_kva, apparent_power_l2_kva,
                apparent_power_l3_kva, apparent_power_total_kva,
                power_factor_l1, power_factor_l2, power_factor_l3, power_factor_total,
                frequency_hz,
                voltage_avg_ll, voltage_avg_ln, current_avg,
                voltage_asymmetry, current_asymmetry,
                thd_voltage_l1, thd_voltage_l2, thd_voltage_l3,
                thd_current_l1, thd_current_l2, thd_current_l3
            ) VALUES (
                $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15,
                $16, $17, $18, $19, $20, $21, $22, $23, $24, $25, $26, $27, $28,
                $29, $30, $31, $32, $33, $34, $35, $36, $37, $38, $39
            )
        """
        async with self.pool.acquire() as conn:
            await conn.execute(
                query,
                reading.timestamp,
                reading.meter_id,
                reading.active_power_kw,
                reading.voltage_l1_n,
                reading.voltage_l2_n,
                reading.voltage_l3_n,
                reading.voltage_l1_l2,
                reading.voltage_l2_l3,
                reading.voltage_l3_l1,
                reading.current_l1,
                reading.current_l2,
                reading.current_l3,
                reading.active_power_l1_kw,
                reading.active_power_l2_kw,
                reading.active_power_l3_kw,
                reading.reactive_power_l1_kvar,
                reading.reactive_power_l2_kvar,
                reading.reactive_power_l3_kvar,
                reading.reactive_power_total_kvar,
                reading.apparent_power_l1_kva,
                reading.apparent_power_l2_kva,
                reading.apparent_power_l3_kva,
                reading.apparent_power_total_kva,
                reading.power_factor_l1,
                reading.power_factor_l2,
                reading.power_factor_l3,
                reading.power_factor_total,
                reading.frequency_hz,
                reading.voltage_avg_ll,
                reading.voltage_avg_ln,
                reading.current_avg,
                reading.voltage_asymmetry,
                reading.current_asymmetry,
                reading.thd_voltage_l1,
                reading.thd_voltage_l2,
                reading.thd_voltage_l3,
                reading.thd_current_l1,
                reading.thd_current_l2,
                reading.thd_current_l3,
            )

    async def save_measurement(self, m: Measurement) -> None:
        """Save 15-minute measurement."""
        query = """
            INSERT INTO measurements
                (time, meter_id, active_energy_import_kwh, reactive_energy_ind_kvarh,
                 reactive_energy_cap_kvarh, avg_power_15min_kw, max_power_15min_kw)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            ON CONFLICT (time, meter_id) DO UPDATE SET
                active_energy_import_kwh = EXCLUDED.active_energy_import_kwh,
                reactive_energy_ind_kvarh = EXCLUDED.reactive_energy_ind_kvarh,
                reactive_energy_cap_kvarh = EXCLUDED.reactive_energy_cap_kvarh,
                avg_power_15min_kw = EXCLUDED.avg_power_15min_kw,
                max_power_15min_kw = EXCLUDED.max_power_15min_kw
        """
        async with self.pool.acquire() as conn:
            await conn.execute(query, m.time, m.meter_id, m.active_energy_import_kwh,
                               m.reactive_energy_ind_kvarh, m.reactive_energy_cap_kvarh,
                               m.avg_power_15min_kw, m.max_power_15min_kw)

    async def get_max_power_in_window(self, meter_id: int, start: datetime, end: datetime) -> float | None:
        """Get the maximum instantaneous power recorded in a time window."""
        query = "SELECT MAX(active_power_kw) FROM power_readings WHERE meter_id = $1 AND time >= $2 AND time < $3"
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, meter_id, start, end)

    async def get_power_readings_in_window(self, meter_id: int, start: datetime, end: datetime) -> list[PowerReading]:
        query = "SELECT time, meter_id, active_power_kw FROM power_readings WHERE meter_id = $1 AND time >= $2 AND time < $3 ORDER BY time"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, meter_id, start, end)
            return [PowerReading(meter_id=r["meter_id"], meter_name="", timestamp=r["time"], active_power_kw=r["active_power_kw"]) for r in rows]

    async def calculate_energy_in_window(self, meter_id: int, window_start: datetime) -> float:
        now = datetime.now(timezone.utc)
        readings = await self.get_power_readings_in_window(meter_id, window_start, now)
        if not readings:
            return 0.0
        if len(readings) < 2:
            return readings[-1].active_power_kw * (now - window_start).total_seconds() / 3600

        # Before the first reading assume its power, as in get_topology_snapshot
        total_energy = readings[0].active_power_kw * (readings[0].timestamp - window_start).total_seconds() / 3600
        for i in range(1, len(readings)):
            dt = (readings[i].timestamp - readings[i-1].timestamp).total_seconds() / 3600
            total_energy += (readings[i].active_power_kw + readings[i-1].active_power_kw) / 2 * dt
        total_energy += readings[-1].active_power_kw * (now - readings[-1].timestamp).total_seconds() / 3600
        return total_energy

    async def get_last_measurement(self, meter_id: int) -> Measurement | None:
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

    async def update_notification_status(
        self,
        alert_id: int,
        notified_email: bool = False,
        notified_telegram: bool = False,
    ) -> None:
        query = "UPDATE power_guard_alerts SET notified_email = $2, notified_telegram = $3 WHERE id = $1"
        async with self.pool.acquire() as conn:
            await conn.execute(query, alert_id, notified_email, notified_telegram)

    async def check_recent_alert_exists(
        self,
        meter_id: int,
        alert_type: AlertType,
        within_minutes: int = 5,
    ) -> bool:
        query = "SELECT EXISTS(SELECT 1 FROM power_guard_alerts WHERE meter_id = $1 AND alert_type = $2 AND time > NOW() - INTERVAL '1 minute' * $3)"
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, meter_id, alert_type.value, within_minutes)


class SettingsRepository:
    """Repository for global application settings."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def get_settings(self) -> dict:
        query = "SELECT key, value FROM app_settings"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            s = {row['key']: row['value'] for row in rows}
            return {
                "energy_price_kwh": float(s.get("energy_price_kwh", 0.65)),
                "currency": s.get("currency", "PLN"),
                "thd_alarm_threshold_pct": float(s.get("thd_alarm_threshold_pct", 8.0)),
                "energy_guard_correlation_window_sec": int(s.get("energy_guard_correlation_window_sec", 120)),
                "site_contracted_power_kw": float(s["site_contracted_power_kw"]) if "site_contracted_power_kw" in s else None,
                "site_meter_ids": json.loads(s.get("site_meter_ids", "[]")),
            }

    async def get_site_connection(self) -> dict:
        """
        Return the meters that together measure the site and its contracted power.

        Without a choice these are the active meters with no active meter above. A chosen meter
        that no longer exists, or lies below another chosen one, is left out: its energy would
        be counted twice. With one meter and no contracted power entered, the limit of that
        meter applies; with several there is no telling, so the power is None.
        """
        settings = await self.get_settings()
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT id, parent_meter_id, contracted_power_kw, is_active FROM meters_config ORDER BY id")
        meters = {r["id"]: r for r in rows}
        chosen = {i for i in settings["site_meter_ids"] if i in meters}
        chosen = chosen or {i for i, r in meters.items() if r["is_active"]}

        def below_chosen(meter_id: int) -> bool:
            seen = {meter_id}
            parent = meters[meter_id]["parent_meter_id"]
            while parent is not None and parent not in seen:
                if parent in chosen:
                    return True
                seen.add(parent)
                parent = meters[parent]["parent_meter_id"]
            return False

        meter_ids = [i for i in meters if i in chosen and not below_chosen(i)]
        power = settings["site_contracted_power_kw"]
        if power is None and len(meter_ids) == 1:
            power = float(meters[meter_ids[0]]["contracted_power_kw"])
        return {"meter_ids": meter_ids, "contracted_power_kw": power}

    async def update_site_connection(self, changes: dict) -> None:
        """Save site_contracted_power_kw (None forgets it) and site_meter_ids, whichever is given."""
        upsert = "INSERT INTO app_settings (key, value, updated_at) VALUES ($1, $2, NOW()) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW()"
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                if changes.get("site_contracted_power_kw") is not None:
                    await conn.execute(upsert, 'site_contracted_power_kw', str(changes["site_contracted_power_kw"]))
                elif "site_contracted_power_kw" in changes:
                    await conn.execute("DELETE FROM app_settings WHERE key = 'site_contracted_power_kw'")
                if changes.get("site_meter_ids") is not None:
                    await conn.execute(upsert, 'site_meter_ids', json.dumps(sorted(set(changes["site_meter_ids"]))))

    async def get_energy_guard_settings(self) -> dict:
        """Return EnergyGuard thresholds with fallback defaults (no DB migration required)."""
        query = "SELECT key, value FROM app_settings WHERE key IN ('thd_alarm_threshold_pct', 'energy_guard_correlation_window_sec')"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query)
            s = {row['key']: row['value'] for row in rows}
            return {
                "thd_alarm_threshold_pct": float(s.get("thd_alarm_threshold_pct", 8.0)),
                "energy_guard_correlation_window_sec": int(s.get("energy_guard_correlation_window_sec", 120)),
            }

    async def update_price(self, price: float) -> None:
        query = "INSERT INTO app_settings (key, value, updated_at) VALUES ('energy_price_kwh', $1, NOW()) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW()"
        async with self.pool.acquire() as conn:
            await conn.execute(query, str(price))

    async def update_energy_guard_settings(
        self,
        thd_threshold: float | None,
        correlation_window_sec: int | None,
    ) -> None:
        upsert = "INSERT INTO app_settings (key, value, updated_at) VALUES ($1, $2, NOW()) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW()"
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                if thd_threshold is not None:
                    await conn.execute(upsert, 'thd_alarm_threshold_pct', str(thd_threshold))
                if correlation_window_sec is not None:
                    await conn.execute(upsert, 'energy_guard_correlation_window_sec', str(correlation_window_sec))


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

    async def get_user_by_username(self, username: str) -> UserInDB | None:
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

    async def generate_report(
        self,
        meter_ids: list[int],
        date_from: datetime,
        date_to: datetime,
        granularity: str,
        rate: float,
    ) -> dict | None:
        if not meter_ids:
            return None
        intervals = {
            "15m": timedelta(minutes=15),
            "1h": timedelta(hours=1),
            "1d": timedelta(days=1),
            "1w": timedelta(weeks=1)
        }
        interval = intervals.get(granularity, timedelta(hours=1))

        # Advanced query: Calculate per-meter energy deltas and fetch real peaks (prioritize persistent archive)
        query = """
            -- A reading taken at T holds the energy used since the previous one, so it
            -- belongs to the interval that starts at T - 15 min, not to the one at T.
            WITH readings AS (
                SELECT time, meter_id, max_power_15min_kw, active_energy_import_kwh
                FROM measurements
                WHERE meter_id = ANY($1::int[])
                  AND time >= $2::timestamptz + interval '15 minutes'
                  AND time < $3::timestamptz + interval '15 minutes'
                UNION ALL
                -- The last reading before the period, however old: energy used during
                -- an outage is counted where readings resume.
                SELECT prev.*
                FROM (SELECT DISTINCT unnest($1::int[]) AS id) m
                CROSS JOIN LATERAL (
                    SELECT time, meter_id, max_power_15min_kw, active_energy_import_kwh
                    FROM measurements
                    WHERE meter_id = m.id AND time < $2::timestamptz + interval '15 minutes'
                    ORDER BY time DESC
                    LIMIT 1
                ) prev
            ),
            per_reading_deltas AS (
                SELECT
                    time - interval '15 minutes' AS interval_start,
                    meter_id,
                    max_power_15min_kw,
                    active_energy_import_kwh
                        - LAG(active_energy_import_kwh) OVER (PARTITION BY meter_id ORDER BY time) AS delta_kwh
                FROM readings
            ),
            per_meter_deltas AS (
                SELECT
                    time_bucket($4::interval, interval_start) AS bucket,
                    meter_id,
                    MAX(max_power_15min_kw) AS archived_peak_kw,
                    SUM(GREATEST(delta_kwh, 0)) AS delta_kwh  -- negative = counter reset
                FROM per_reading_deltas
                WHERE interval_start >= $2::timestamptz
                GROUP BY 1, 2
            ),
            per_meter_peaks AS (
                SELECT
                    time_bucket($4::interval, time) AS bucket,
                    meter_id,
                    MAX(active_power_kw) AS live_peak_kw
                FROM power_readings
                -- Raw readings are many: skip them when the archive has every peak
                WHERE EXISTS (SELECT 1 FROM per_meter_deltas WHERE archived_peak_kw IS NULL)
                  AND meter_id = ANY($1::int[])
                  AND time >= $2::timestamptz
                  AND time < $3::timestamptz
                GROUP BY 1, 2
            ),
            aggregated_data AS (
                SELECT
                    e.bucket,
                    SUM(COALESCE(e.delta_kwh, 0)) AS total_energy_kwh,
                    -- Use archived peak if exists, otherwise try live readings, otherwise fallback to avg
                    SUM(COALESCE(e.archived_peak_kw, p.live_peak_kw)) AS total_max_power_kw
                FROM per_meter_deltas e
                LEFT JOIN per_meter_peaks p ON e.bucket = p.bucket AND e.meter_id = p.meter_id
                GROUP BY 1
            )
            SELECT *,
                   total_energy_kwh / (EXTRACT(EPOCH FROM $4::interval) / 3600.0) AS calculated_avg_power_kw
            FROM aggregated_data ORDER BY bucket;
        """

        async with self.pool.acquire() as conn:
            names_rows = await conn.fetch("SELECT name, location FROM meters_config WHERE id = ANY($1::int[]) ORDER BY (location IS NULL OR location = ''), LOWER(location), LOWER(name)", meter_ids)
            if not names_rows:
                return None

            name_parts = []
            for r in names_rows:
                display_name = r["name"]
                if r["location"]:
                    display_name += f" ({r['location']})"
                name_parts.append(display_name)

            device_name = ", ".join(name_parts)
            rows = await conn.fetch(query, meter_ids, date_from, date_to, interval)

            data_points = []
            global_max_power = 0.0
            total_e = 0.0
            for r in rows:
                e = r["total_energy_kwh"] if r["total_energy_kwh"] is not None else 0.0
                total_e += e

                avg_p = r["calculated_avg_power_kw"] or 0.0
                max_p = r["total_max_power_kw"] or 0.0

                if max_p > global_max_power:
                    global_max_power = max_p

                data_points.append({
                    "time": r["bucket"],
                    "active_energy_kwh": round(e, 3),
                    "cost_pln": round(e * rate, 2),
                    "avg_power_kw": round(avg_p, 2),
                    "max_power_kw": round(max_p, 2)
                })

            return {"device_name": device_name, "period_start": date_from, "period_end": date_to,
                    "total_energy_kwh": round(total_e, 2), "total_cost_pln": round(total_e * rate, 2),
                    "max_power_kw": round(global_max_power, 2), "data": data_points}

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


class EventRepository:
    """Repository for managing system events and logs."""

    def __init__(self, pool: Pool):
        self.pool = pool

    async def save_event(self, event: SystemEvent) -> None:
        """Save a new system event to the database."""
        query = """
            INSERT INTO system_events
                (time, source_type, source_id, event_type, severity, message, duration_sec)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
        """
        async with self.pool.acquire() as conn:
            await conn.execute(
                query,
                event.time,
                event.source_type,
                event.source_id,
                event.event_type.value,
                event.severity.value,
                event.message,
                event.duration_sec
            )

    async def get_recent_events(self, limit: int = 100) -> list[dict]:
        """Get the most recent system events."""
        query = """
            SELECT e.*, m.name as meter_name
            FROM system_events e
            LEFT JOIN meters_config m ON e.source_id = m.id
            ORDER BY e.time DESC
            LIMIT $1
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, limit)
            return [dict(row) for row in rows]

    async def get_last_event_by_type(self, source_id: int, event_type: SystemEventType) -> dict | None:
        """Get the most recent event of a specific type for a source."""
        query = """
            SELECT * FROM system_events
            WHERE source_id = $1 AND event_type = $2
            ORDER BY time DESC LIMIT 1
        """
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, source_id, event_type.value)
            return dict(row) if row else None
