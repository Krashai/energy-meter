"""
Async Modbus TCP Client for Siemens PAC3200.

This module provides an asynchronous Modbus TCP client optimized for
reading PAC3200 power meters with proper Float32/Float64 Big Endian decoding.

Compatible with pymodbus 3.9+ (BinaryPayloadDecoder was deprecated).
"""

import asyncio
import struct
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException

from src.config import settings
from src.logging_config import get_logger
from src.models import MeterConfig, PowerReading, EnergyReading
from src.modbus.pac3200_registers import (
    PAC3200Registers,
    RegisterDef,
    RegisterType,
    POWER_REGISTER,
    ENERGY_IMPORT_REGISTER,
    ENERGY_REACTIVE_IND_REGISTER,
    ENERGY_REACTIVE_CAP_REGISTER,
)

logger = get_logger(__name__)


class ModbusError(Exception):
    """Custom exception for Modbus communication errors."""
    pass


class ModbusClient:
    """
    Async Modbus TCP client for PAC3200 power meters.
    
    Features:
    - Async connection management
    - Float32/Float64 Big Endian decoding (Siemens standard)
    - Automatic retry with exponential backoff
    - Connection pooling per meter
    """
    
    def __init__(self, meter: MeterConfig):
        """
        Initialize Modbus client for a specific meter.
        
        Args:
            meter: Meter configuration with IP address and settings
        """
        self.meter = meter
        self.host = str(meter.ip_address)
        self.port = meter.modbus_port
        self.unit_id = meter.modbus_unit_id
        self._client: Optional[AsyncModbusTcpClient] = None
        self._lock = asyncio.Lock()
    
    async def connect(self) -> bool:
        """
        Establish connection to the Modbus device.
        
        Returns:
            True if connection successful, False otherwise
        """
        async with self._lock:
            if self._client is not None and self._client.connected:
                return True
            
            try:
                self._client = AsyncModbusTcpClient(
                    host=self.host,
                    port=self.port,
                    timeout=settings.modbus.timeout_seconds,
                )
                connected = await self._client.connect()
                
                if connected:
                    logger.info(
                        "modbus_connected",
                        meter_name=self.meter.name,
                        host=self.host,
                        port=self.port
                    )
                else:
                    logger.warning(
                        "modbus_connection_failed",
                        meter_name=self.meter.name,
                        host=self.host
                    )
                
                return connected
                
            except Exception as e:
                logger.error(
                    "modbus_connection_error",
                    meter_name=self.meter.name,
                    host=self.host,
                    error=str(e)
                )
                return False
    
    async def disconnect(self) -> None:
        """Close the Modbus connection."""
        async with self._lock:
            if self._client is not None:
                self._client.close()
                self._client = None
                logger.debug("modbus_disconnected", meter_name=self.meter.name)
    
    @asynccontextmanager
    async def connection(self) -> AsyncGenerator["ModbusClient", None]:
        """
        Context manager for safe connection handling.
        
        Yields:
            Self with active connection
        """
        try:
            await self.connect()
            yield self
        finally:
            await self.disconnect()
    
    async def _read_registers_with_retry(
        self, 
        address: int, 
        count: int
    ) -> list[int]:
        """
        Read holding registers with retry logic.
        
        Args:
            address: Starting register address (0-based)
            count: Number of registers to read
            
        Returns:
            List of register values
            
        Raises:
            ModbusError: If read fails after all retries
        """
        last_error: Optional[Exception] = None
        
        for attempt in range(settings.modbus.retries):
            try:
                if not await self.connect():
                    raise ModbusError(f"Cannot connect to {self.meter.name}")
                
                result = await self._client.read_holding_registers(
                    address=address,
                    count=count,
                    slave=self.unit_id
                )
                
                if result.isError():
                    raise ModbusError(f"Modbus error: {result}")
                
                return result.registers
                
            except ModbusException as e:
                last_error = e
                logger.warning(
                    "modbus_read_retry",
                    meter_name=self.meter.name,
                    address=address,
                    attempt=attempt + 1,
                    error=str(e)
                )
                
                if attempt < settings.modbus.retries - 1:
                    await asyncio.sleep(
                        settings.modbus.retry_delay_seconds * (2 ** attempt)
                    )
                    # Force reconnection
                    await self.disconnect()
        
        raise ModbusError(
            f"Failed to read from {self.meter.name} after {settings.modbus.retries} attempts: {last_error}"
        )
    
    def _decode_float32_be(self, registers: list[int]) -> float:
        """
        Decode Float32 Big Endian (Siemens format).
        
        The PAC3200 uses Big Endian for both byte and word order.
        Uses struct module for compatibility with pymodbus 3.9+.
        
        Args:
            registers: Two 16-bit registers
            
        Returns:
            Decoded float value
        """
        # Pack registers as big-endian unsigned shorts, then unpack as big-endian float
        packed = struct.pack('>HH', registers[0], registers[1])
        return struct.unpack('>f', packed)[0]
    
    def _decode_float64_be(self, registers: list[int]) -> float:
        """
        Decode Float64 Big Endian (Siemens format).
        
        Uses struct module for compatibility with pymodbus 3.9+.
        
        Args:
            registers: Four 16-bit registers
            
        Returns:
            Decoded double value
        """
        # Pack 4 registers as big-endian unsigned shorts, then unpack as big-endian double
        packed = struct.pack('>HHHH', registers[0], registers[1], registers[2], registers[3])
        return struct.unpack('>d', packed)[0]
    
    async def read_register(self, register: RegisterDef) -> float:
        """
        Read a single register definition and decode value.
        
        Args:
            register: Register definition from PAC3200Registers
            
        Returns:
            Decoded float value
        """
        registers = await self._read_registers_with_retry(
            register.address, 
            register.count
        )
        
        if register.reg_type == RegisterType.FLOAT32:
            return self._decode_float32_be(registers)
        elif register.reg_type == RegisterType.FLOAT64:
            return self._decode_float64_be(registers)
        elif register.reg_type == RegisterType.UINT32:
            return float((registers[0] << 16) | registers[1])
        elif register.reg_type == RegisterType.UINT16:
            return float(registers[0])
        else:
            raise ValueError(f"Unsupported register type: {register.reg_type}")
    
    async def read_active_power_kw(self) -> float:
        """
        Read instantaneous total active power.
        
        Returns:
            Active power in kW (converted from W)
        """
        power_w = await self.read_register(POWER_REGISTER)
        return power_w / 1000.0  # Convert W to kW
    
    async def read_power_reading(self) -> PowerReading:
        """
        Read power for Power Guard loop.
        
        Returns:
            PowerReading with current active power
        """
        from datetime import datetime, timezone
        
        power_kw = await self.read_active_power_kw()
        
        return PowerReading(
            meter_id=self.meter.id,
            meter_name=self.meter.name,
            timestamp=datetime.now(timezone.utc),
            active_power_kw=power_kw
        )
    
    async def read_energy_counters(self) -> EnergyReading:
        """
        Read energy counters for Archiver loop.
        
        Returns:
            EnergyReading with all energy counter values
        """
        from datetime import datetime, timezone
        
        # Read all energy counters
        active_import_wh = await self.read_register(ENERGY_IMPORT_REGISTER)
        reactive_ind_varh = await self.read_register(ENERGY_REACTIVE_IND_REGISTER)
        reactive_cap_varh = await self.read_register(ENERGY_REACTIVE_CAP_REGISTER)
        
        return EnergyReading(
            meter_id=self.meter.id,
            meter_name=self.meter.name,
            timestamp=datetime.now(timezone.utc),
            active_energy_import_kwh=active_import_wh / 1000.0,  # Wh to kWh
            reactive_energy_ind_kvarh=reactive_ind_varh / 1000.0,  # varh to kvarh
            reactive_energy_cap_kvarh=reactive_cap_varh / 1000.0,  # varh to kvarh
        )


async def read_power_safe(meter: MeterConfig) -> Optional[PowerReading]:
    """
    Safely read power from a meter with error handling.
    
    This function isolates errors per meter - one failing meter
    does not affect others.
    
    Args:
        meter: Meter configuration
        
    Returns:
        PowerReading if successful, None if failed
    """
    client = ModbusClient(meter)
    try:
        async with client.connection():
            return await client.read_power_reading()
    except Exception as e:
        logger.error(
            "power_read_failed",
            meter_name=meter.name,
            meter_ip=str(meter.ip_address),
            error=str(e)
        )
        return None


async def read_energy_safe(meter: MeterConfig) -> Optional[EnergyReading]:
    """
    Safely read energy counters from a meter with error handling.
    
    Args:
        meter: Meter configuration
        
    Returns:
        EnergyReading if successful, None if failed
    """
    client = ModbusClient(meter)
    try:
        async with client.connection():
            return await client.read_energy_counters()
    except Exception as e:
        logger.error(
            "energy_read_failed",
            meter_name=meter.name,
            meter_ip=str(meter.ip_address),
            error=str(e)
        )
        return None
