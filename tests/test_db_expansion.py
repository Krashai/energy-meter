"""
Integration test for database persistence with the expanded PowerReading model.
"""

from datetime import datetime, timezone

import pytest
from asyncpg import Pool

from src.database.repository import MeasurementRepository
from src.models import PowerReading


@pytest.mark.asyncio
async def test_save_full_power_reading_to_db(test_db_pool: Pool) -> None:
    """
    Verify that a PowerReading object with all electrical parameters
    can be successfully saved to the 'power_readings' table.
    """
    repo = MeasurementRepository(test_db_pool)

    # Create a full reading object
    reading = PowerReading(
        meter_id=1,
        meter_name="Integration Test Meter",
        timestamp=datetime.now(timezone.utc),
        active_power_kw=150.7,
        voltage_l1_n=231.5,
        voltage_l2_n=232.0,
        voltage_l3_n=230.8,
        voltage_l1_l2=401.2,
        voltage_l2_l3=400.5,
        voltage_l3_l1=402.0,
        current_l1=25.4,
        current_l2=24.8,
        current_l3=26.1,
        active_power_l1_kw=5.8,
        active_power_l2_kw=5.7,
        active_power_l3_kw=6.0,
        reactive_power_l1_kvar=1.2,
        reactive_power_l2_kvar=1.1,
        reactive_power_l3_kvar=1.3,
        reactive_power_total_kvar=3.6,
        apparent_power_l1_kva=6.0,
        apparent_power_l2_kva=5.9,
        apparent_power_l3_kva=6.2,
        apparent_power_total_kva=18.1,
        power_factor_l1=0.96,
        power_factor_l2=0.97,
        power_factor_l3=0.95,
        power_factor_total=0.96,
        frequency_hz=50.01,
        voltage_avg_ll=401.23,
        voltage_avg_ln=231.43,
        current_avg=25.43,
        voltage_asymmetry=0.3,
        current_asymmetry=1.2,
        thd_voltage_l1=1.1,
        thd_voltage_l2=1.2,
        thd_voltage_l3=1.0,
        thd_current_l1=2.5,
        thd_current_l2=2.4,
        thd_current_l3=2.6,
    )

    # First, we need a meter in the config table because of FK constraint
    async with test_db_pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO meters_config (id, ip_address, name, contracted_power_kw) VALUES ($1, $2, $3, $4)",
            1,
            "127.0.0.1",
            "Integration Test Meter",
            200.0,
        )
        # The explicit id bypasses the sequence; move it so later inserts don't collide
        await conn.execute(
            "SELECT setval(pg_get_serial_sequence('meters_config', 'id'), "
            "GREATEST(1, (SELECT last_value FROM meters_config_id_seq)))"
        )

    # Execute save
    await repo.save_power_reading(reading)

    # Verify by reading back from database
    async with test_db_pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM power_readings WHERE meter_id = 1 ORDER BY time DESC LIMIT 1"
        )

        assert row is not None
        assert row["active_power_kw"] == pytest.approx(150.7)
        assert row["voltage_l1_n"] == pytest.approx(231.5)
        assert row["current_l1"] == pytest.approx(25.4)
        assert row["thd_voltage_l1"] == pytest.approx(1.1)
        assert row["frequency_hz"] == pytest.approx(50.01)
        assert row["voltage_asymmetry"] == pytest.approx(0.3)
        assert row["reactive_power_total_kvar"] == pytest.approx(3.6)


@pytest.mark.asyncio
async def test_save_minimal_power_reading_to_db(test_db_pool: Pool) -> None:
    """
    Verify that a minimal PowerReading (backward compatibility)
    can be saved without errors, leaving other columns as NULL.
    """
    repo = MeasurementRepository(test_db_pool)

    # Minimal reading
    reading = PowerReading(meter_id=1, meter_name="Minimal Test", active_power_kw=45.0)

    # Execute save
    await repo.save_power_reading(reading)

    # Verify result
    async with test_db_pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM power_readings WHERE active_power_kw = 45.0 ORDER BY time DESC LIMIT 1"
        )
        assert row is not None
        assert row["voltage_l1_n"] is None
        assert row["thd_current_l1"] is None
