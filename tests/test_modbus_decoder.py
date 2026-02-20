"""
Unit tests for Siemens PAC3200 Modbus decoding with full electrical profile.
"""

import struct
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.modbus.client import ModbusClient
from src.modbus.pac3200_registers import PAC3200Registers
from src.models import MeterConfig, PowerReading


def encode_float32_be(val: float) -> list[int]:
    """Helper to encode float to 2 Modbus registers (Big Endian)."""
    packed = struct.pack(">f", val)
    return list(struct.unpack(">HH", packed))


@pytest.fixture
def mock_meter() -> MeterConfig:
    return MeterConfig(
        id=1,
        ip_address="192.168.1.100",
        name="Test PAC3200",
        contracted_power_kw=100.0,
        modbus_unit_id=1,
        modbus_port=502,
    )


@pytest.mark.asyncio
async def test_read_power_reading_full_decoding(mock_meter: MeterConfig) -> None:
    """
    Test that read_power_reading_full correctly decodes bulk register blocks
    into a comprehensive PowerReading model.
    """
    client = ModbusClient(mock_meter)

    # --- Mock Block 1 (Addresses 1-64, 64 registers / 32 floats) ---
    block1_regs = [0] * 64

    def set_val(regs: list[int], block_start: int, target_addr: int, val: float) -> None:
        idx = target_addr - block_start
        encoded = encode_float32_be(val)
        regs[idx] = encoded[0]
        regs[idx + 1] = encoded[1]

    addr1, _ = PAC3200Registers.get_bulk_instant_block1()

    # Fill some test values in Block 1
    set_val(block1_regs, addr1, PAC3200Registers.VOLTAGE_L1_N.address, 230.5)
    set_val(block1_regs, addr1, PAC3200Registers.CURRENT_L1.address, 10.2)
    set_val(block1_regs, addr1, PAC3200Registers.ACTIVE_POWER_TOTAL.address, 5000.0)  # 5kW
    set_val(block1_regs, addr1, PAC3200Registers.POWER_FACTOR_TOTAL.address, 0.95)
    set_val(block1_regs, addr1, PAC3200Registers.FREQUENCY.address, 50.02)
    set_val(block1_regs, addr1, PAC3200Registers.VOLTAGE_ASYMMETRY.address, 0.4)

    # --- Mock Block 2 (Addresses 143-154, 12 registers / 6 floats) ---
    block2_regs = [0] * 12
    addr2, _ = PAC3200Registers.get_bulk_instant_block2()

    set_val(block2_regs, addr2, PAC3200Registers.THD_VOLTAGE_L1_N.address, 1.5)
    set_val(block2_regs, addr2, PAC3200Registers.THD_CURRENT_L1.address, 3.2)

    # Mock the _read_registers_with_retry method
    client._read_registers_with_retry = AsyncMock()  # type: ignore
    client._read_registers_with_retry.side_effect = [block1_regs, block2_regs]

    # Execute decoding
    reading = await client.read_power_reading_full()

    # Verify results
    assert isinstance(reading, PowerReading)
    assert reading.meter_id == mock_meter.id
    assert reading.active_power_kw == pytest.approx(5.0)  # 5000W -> 5kW
    assert reading.voltage_l1_n == pytest.approx(230.5)
    assert reading.current_l1 == pytest.approx(10.2)
    assert reading.power_factor_total == pytest.approx(0.95)
    assert reading.frequency_hz == pytest.approx(50.02)
    assert reading.voltage_asymmetry == pytest.approx(0.4)
    assert reading.thd_voltage_l1 == pytest.approx(1.5)
    assert reading.thd_current_l1 == pytest.approx(3.2)

    # Verify mock calls
    assert client._read_registers_with_retry.call_count == 2
    client._read_registers_with_retry.assert_any_call(1, 64)
    client._read_registers_with_retry.assert_any_call(143, 12)


@pytest.mark.asyncio
async def test_backward_compatibility_minimal_reading() -> None:
    """
    Verify that PowerReading can still be instantiated with minimal data
    (only active_power_kw) for backward compatibility.
    """
    reading = PowerReading(meter_id=1, meter_name="Test", active_power_kw=10.0)
    assert reading.voltage_l1_n is None
    assert reading.thd_voltage_l1 is None
    assert reading.active_power_kw == 10.0
