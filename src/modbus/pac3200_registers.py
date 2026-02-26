"""
Siemens PAC3200 Modbus Register Mapping.

This module defines register addresses for the Siemens SENTRON PAC3200 power meter.
The PAC3200 uses Modbus TCP with Float32 Big Endian encoding (Siemens standard).

Reference: Siemens PAC3200 Manual, Modbus Register Description
"""

from dataclasses import dataclass
from enum import Enum
from typing import NamedTuple


class RegisterType(Enum):
    """Modbus register data types."""

    FLOAT32 = "float32"  # 2 registers, Big Endian
    FLOAT64 = "float64"  # 4 registers, Big Endian
    UINT16 = "uint16"    # 1 register
    UINT32 = "uint32"    # 2 registers


class RegisterDef(NamedTuple):
    """Register definition with address and type."""

    address: int       # Modbus register address (0-based)
    count: int         # Number of 16-bit registers to read
    reg_type: RegisterType
    unit: str          # Engineering unit
    description: str


@dataclass(frozen=True)
class PAC3200Registers:
    """
    Siemens PAC3200 Modbus Register Map.

    Note: Addresses are 0-based for pymodbus. Siemens documentation uses 1-based.
    Subtract 1 from manual addresses.

    The PAC3200 uses:
    - Byte order: Big Endian (most significant byte first)
    - Word order: Big Endian (most significant word first)
    This is standard Siemens encoding.
    """

    # =========================================================================
    # INSTANTANEOUS VALUES (BLOK 1 - for Power Guard and Quality Analysis)
    # =========================================================================

    # Voltage (Line to Neutral)
    VOLTAGE_L1_N = RegisterDef(1, 2, RegisterType.FLOAT32, "V", "Voltage L1-N")
    VOLTAGE_L2_N = RegisterDef(3, 2, RegisterType.FLOAT32, "V", "Voltage L2-N")
    VOLTAGE_L3_N = RegisterDef(5, 2, RegisterType.FLOAT32, "V", "Voltage L3-N")

    # Voltage (Line to Line)
    VOLTAGE_L1_L2 = RegisterDef(7, 2, RegisterType.FLOAT32, "V", "Voltage L1-L2")
    VOLTAGE_L2_L3 = RegisterDef(9, 2, RegisterType.FLOAT32, "V", "Voltage L2-L3")
    VOLTAGE_L3_L1 = RegisterDef(11, 2, RegisterType.FLOAT32, "V", "Voltage L3-L1")

    # Current
    CURRENT_L1 = RegisterDef(13, 2, RegisterType.FLOAT32, "A", "Current L1")
    CURRENT_L2 = RegisterDef(15, 2, RegisterType.FLOAT32, "A", "Current L2")
    CURRENT_L3 = RegisterDef(17, 2, RegisterType.FLOAT32, "A", "Current L3")

    # Apparent Power (Phase)
    APPARENT_POWER_L1 = RegisterDef(19, 2, RegisterType.FLOAT32, "VA", "Apparent Power L1")
    APPARENT_POWER_L2 = RegisterDef(21, 2, RegisterType.FLOAT32, "VA", "Apparent Power L2")
    APPARENT_POWER_L3 = RegisterDef(23, 2, RegisterType.FLOAT32, "VA", "Apparent Power L3")

    # Active Power (Phase)
    ACTIVE_POWER_L1 = RegisterDef(25, 2, RegisterType.FLOAT32, "W", "Active Power L1")
    ACTIVE_POWER_L2 = RegisterDef(27, 2, RegisterType.FLOAT32, "W", "Active Power L2")
    ACTIVE_POWER_L3 = RegisterDef(29, 2, RegisterType.FLOAT32, "W", "Active Power L3")

    # Reactive Power (Phase)
    REACTIVE_POWER_L1 = RegisterDef(31, 2, RegisterType.FLOAT32, "var", "Reactive Power L1")
    REACTIVE_POWER_L2 = RegisterDef(33, 2, RegisterType.FLOAT32, "var", "Reactive Power L2")
    REACTIVE_POWER_L3 = RegisterDef(35, 2, RegisterType.FLOAT32, "var", "Reactive Power L3")

    # Power Factor (Phase)
    POWER_FACTOR_L1 = RegisterDef(37, 2, RegisterType.FLOAT32, "", "Power Factor L1")
    POWER_FACTOR_L2 = RegisterDef(39, 2, RegisterType.FLOAT32, "", "Power Factor L2")
    POWER_FACTOR_L3 = RegisterDef(41, 2, RegisterType.FLOAT32, "", "Power Factor L3")

    # THD Voltage (THDu)
    THD_VOLTAGE_L1_N = RegisterDef(43, 2, RegisterType.FLOAT32, "%", "THD Voltage L1-N")
    THD_VOLTAGE_L2_N = RegisterDef(45, 2, RegisterType.FLOAT32, "%", "THD Voltage L2-N")
    THD_VOLTAGE_L3_N = RegisterDef(47, 2, RegisterType.FLOAT32, "%", "THD Voltage L3-N")

    # THD Current (THDi)
    THD_CURRENT_L1 = RegisterDef(49, 2, RegisterType.FLOAT32, "%", "THD Current L1")
    THD_CURRENT_L2 = RegisterDef(51, 2, RegisterType.FLOAT32, "%", "THD Current L2")
    THD_CURRENT_L3 = RegisterDef(53, 2, RegisterType.FLOAT32, "%", "THD Current L3")

    # Frequency
    FREQUENCY = RegisterDef(55, 2, RegisterType.FLOAT32, "Hz", "Frequency")

    # Average values
    VOLTAGE_AVG_LL = RegisterDef(57, 2, RegisterType.FLOAT32, "V", "Average Voltage L-L")
    VOLTAGE_AVG_LN = RegisterDef(59, 2, RegisterType.FLOAT32, "V", "Average Voltage L-N")
    CURRENT_AVG = RegisterDef(61, 2, RegisterType.FLOAT32, "A", "Average Current")

    # Total Values (CRITICAL for Power Guard)
    APPARENT_POWER_TOTAL = RegisterDef(63, 2, RegisterType.FLOAT32, "VA", "Total Apparent Power")
    ACTIVE_POWER_TOTAL = RegisterDef(65, 2, RegisterType.FLOAT32, "W", "Total Active Power")
    REACTIVE_POWER_TOTAL = RegisterDef(67, 2, RegisterType.FLOAT32, "var", "Total Reactive Power")
    POWER_FACTOR_TOTAL = RegisterDef(69, 2, RegisterType.FLOAT32, "", "Total Power Factor")

    # Asymmetry
    VOLTAGE_ASYMMETRY = RegisterDef(71, 2, RegisterType.FLOAT32, "%", "Voltage Asymmetry")
    CURRENT_ASYMMETRY = RegisterDef(73, 2, RegisterType.FLOAT32, "%", "Current Asymmetry")

    # =========================================================================
    # ENERGY COUNTERS (BLOK 5 - for Archiving)
    # =========================================================================

    # Active Energy Import (consumed from grid)
    ACTIVE_ENERGY_IMPORT = RegisterDef(801, 4, RegisterType.FLOAT64, "Wh", "Active Energy Import")

    # Reactive Energy Inductive (lagging)
    REACTIVE_ENERGY_INDUCTIVE = RegisterDef(
        817, 4, RegisterType.FLOAT64, "varh", "Reactive Energy Inductive"
    )

    # Reactive Energy Capacitive (leading)
    REACTIVE_ENERGY_CAPACITIVE = RegisterDef(
        825, 4, RegisterType.FLOAT64, "varh", "Reactive Energy Capacitive"
    )

    # =========================================================================
    # HELPER METHODS
    # =========================================================================

    @classmethod
    def get_power_guard_registers(cls) -> list[RegisterDef]:
        """Get registers needed for Power Guard loop (fast reading)."""
        return [cls.ACTIVE_POWER_TOTAL]

    @classmethod
    def get_bulk_instant_block(cls) -> tuple[int, int]:
        """
        Block 1: All basic measurements (Voltage, Current, Power, PF, Frequency, Avg, Asymmetry, THD).
        Address 1 to 73. Total count is 74 registers.
        """
        return (1, 74)

    @classmethod
    def get_archiver_registers(cls) -> list[RegisterDef]:
        """Get registers needed for Archiver loop (energy counters)."""
        return [
            cls.ACTIVE_ENERGY_IMPORT,
            cls.REACTIVE_ENERGY_INDUCTIVE,
            cls.REACTIVE_ENERGY_CAPACITIVE,
        ]

    @classmethod
    def get_all_instant_registers(cls) -> list[RegisterDef]:
        """Get all instantaneous measurement registers."""
        return [
            cls.VOLTAGE_L1_N, cls.VOLTAGE_L2_N, cls.VOLTAGE_L3_N,
            cls.VOLTAGE_L1_L2, cls.VOLTAGE_L2_L3, cls.VOLTAGE_L3_L1,
            cls.CURRENT_L1, cls.CURRENT_L2, cls.CURRENT_L3,
            cls.ACTIVE_POWER_L1, cls.ACTIVE_POWER_L2, cls.ACTIVE_POWER_L3, cls.ACTIVE_POWER_TOTAL,
            cls.REACTIVE_POWER_L1, cls.REACTIVE_POWER_L2, cls.REACTIVE_POWER_L3, cls.REACTIVE_POWER_TOTAL,
            cls.POWER_FACTOR_L1, cls.POWER_FACTOR_L2, cls.POWER_FACTOR_L3, cls.POWER_FACTOR_TOTAL,
            cls.FREQUENCY, cls.VOLTAGE_ASYMMETRY, cls.CURRENT_ASYMMETRY,
            cls.THD_VOLTAGE_L1_N, cls.THD_VOLTAGE_L2_N, cls.THD_VOLTAGE_L3_N,
            cls.THD_CURRENT_L1, cls.THD_CURRENT_L2, cls.THD_CURRENT_L3,
        ]


# Convenience constants for common use
POWER_REGISTER = PAC3200Registers.ACTIVE_POWER_TOTAL
ENERGY_IMPORT_REGISTER = PAC3200Registers.ACTIVE_ENERGY_IMPORT
ENERGY_REACTIVE_IND_REGISTER = PAC3200Registers.REACTIVE_ENERGY_INDUCTIVE
ENERGY_REACTIVE_CAP_REGISTER = PAC3200Registers.REACTIVE_ENERGY_CAPACITIVE
