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
    # INSTANTANEOUS VALUES (for Power Guard - fast reading)
    # =========================================================================
    
    # Voltage (Line to Neutral)
    VOLTAGE_L1_N = RegisterDef(0, 2, RegisterType.FLOAT32, "V", "Voltage L1-N")
    VOLTAGE_L2_N = RegisterDef(2, 2, RegisterType.FLOAT32, "V", "Voltage L2-N")
    VOLTAGE_L3_N = RegisterDef(4, 2, RegisterType.FLOAT32, "V", "Voltage L3-N")
    
    # Voltage (Line to Line)
    VOLTAGE_L1_L2 = RegisterDef(6, 2, RegisterType.FLOAT32, "V", "Voltage L1-L2")
    VOLTAGE_L2_L3 = RegisterDef(8, 2, RegisterType.FLOAT32, "V", "Voltage L2-L3")
    VOLTAGE_L3_L1 = RegisterDef(10, 2, RegisterType.FLOAT32, "V", "Voltage L3-L1")
    
    # Current
    CURRENT_L1 = RegisterDef(12, 2, RegisterType.FLOAT32, "A", "Current L1")
    CURRENT_L2 = RegisterDef(14, 2, RegisterType.FLOAT32, "A", "Current L2")
    CURRENT_L3 = RegisterDef(16, 2, RegisterType.FLOAT32, "A", "Current L3")
    
    # Apparent Power
    APPARENT_POWER_L1 = RegisterDef(18, 2, RegisterType.FLOAT32, "VA", "Apparent Power L1")
    APPARENT_POWER_L2 = RegisterDef(20, 2, RegisterType.FLOAT32, "VA", "Apparent Power L2")
    APPARENT_POWER_L3 = RegisterDef(22, 2, RegisterType.FLOAT32, "VA", "Apparent Power L3")
    APPARENT_POWER_TOTAL = RegisterDef(24, 2, RegisterType.FLOAT32, "VA", "Total Apparent Power")
    
    # Active Power (CRITICAL for Power Guard)
    ACTIVE_POWER_L1 = RegisterDef(26, 2, RegisterType.FLOAT32, "W", "Active Power L1")
    ACTIVE_POWER_L2 = RegisterDef(28, 2, RegisterType.FLOAT32, "W", "Active Power L2")
    ACTIVE_POWER_L3 = RegisterDef(30, 2, RegisterType.FLOAT32, "W", "Active Power L3")
    ACTIVE_POWER_TOTAL = RegisterDef(32, 2, RegisterType.FLOAT32, "W", "Total Active Power")
    
    # Reactive Power
    REACTIVE_POWER_L1 = RegisterDef(34, 2, RegisterType.FLOAT32, "var", "Reactive Power L1")
    REACTIVE_POWER_L2 = RegisterDef(36, 2, RegisterType.FLOAT32, "var", "Reactive Power L2")
    REACTIVE_POWER_L3 = RegisterDef(38, 2, RegisterType.FLOAT32, "var", "Reactive Power L3")
    REACTIVE_POWER_TOTAL = RegisterDef(40, 2, RegisterType.FLOAT32, "var", "Total Reactive Power")
    
    # Power Factor
    POWER_FACTOR_L1 = RegisterDef(42, 2, RegisterType.FLOAT32, "", "Power Factor L1")
    POWER_FACTOR_L2 = RegisterDef(44, 2, RegisterType.FLOAT32, "", "Power Factor L2")
    POWER_FACTOR_L3 = RegisterDef(46, 2, RegisterType.FLOAT32, "", "Power Factor L3")
    POWER_FACTOR_TOTAL = RegisterDef(48, 2, RegisterType.FLOAT32, "", "Total Power Factor")
    
    # Frequency
    FREQUENCY = RegisterDef(50, 2, RegisterType.FLOAT32, "Hz", "Frequency")
    
    # Average values (useful for quick assessment)
    VOLTAGE_AVG_LL = RegisterDef(52, 2, RegisterType.FLOAT32, "V", "Average Voltage L-L")
    VOLTAGE_AVG_LN = RegisterDef(54, 2, RegisterType.FLOAT32, "V", "Average Voltage L-N")
    CURRENT_AVG = RegisterDef(56, 2, RegisterType.FLOAT32, "A", "Average Current")
    
    # =========================================================================
    # ENERGY COUNTERS (for Archiving - billing data)
    # =========================================================================
    
    # Active Energy Import (consumed from grid)
    ACTIVE_ENERGY_IMPORT = RegisterDef(801, 4, RegisterType.FLOAT64, "Wh", "Active Energy Import")
    
    # Active Energy Export (fed to grid)
    ACTIVE_ENERGY_EXPORT = RegisterDef(809, 4, RegisterType.FLOAT64, "Wh", "Active Energy Export")
    
    # Reactive Energy Inductive (lagging)
    REACTIVE_ENERGY_INDUCTIVE = RegisterDef(817, 4, RegisterType.FLOAT64, "varh", "Reactive Energy Inductive")
    
    # Reactive Energy Capacitive (leading)
    REACTIVE_ENERGY_CAPACITIVE = RegisterDef(825, 4, RegisterType.FLOAT64, "varh", "Reactive Energy Capacitive")
    
    # Apparent Energy
    APPARENT_ENERGY_IMPORT = RegisterDef(833, 4, RegisterType.FLOAT64, "VAh", "Apparent Energy Import")
    APPARENT_ENERGY_EXPORT = RegisterDef(841, 4, RegisterType.FLOAT64, "VAh", "Apparent Energy Export")
    
    # =========================================================================
    # HELPER METHODS
    # =========================================================================
    
    @classmethod
    def get_power_guard_registers(cls) -> list[RegisterDef]:
        """Get registers needed for Power Guard loop (fast reading)."""
        return [cls.ACTIVE_POWER_TOTAL]
    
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
            cls.FREQUENCY,
        ]


# Convenience constants for common use
POWER_REGISTER = PAC3200Registers.ACTIVE_POWER_TOTAL
ENERGY_IMPORT_REGISTER = PAC3200Registers.ACTIVE_ENERGY_IMPORT
ENERGY_REACTIVE_IND_REGISTER = PAC3200Registers.REACTIVE_ENERGY_INDUCTIVE
ENERGY_REACTIVE_CAP_REGISTER = PAC3200Registers.REACTIVE_ENERGY_CAPACITIVE
