"""pymodbus retried on its own inside every one of our attempts, so MODBUS_RETRIES=3
meant 12 requests and ~39 s per hung meter, delaying the 20 s cycle of all meters."""

from src.config import settings
from src.modbus.client import read_power_safe
from src.models import MeterConfig
from tests.pac3200_simulator import PAC3200Simulator


async def test_hung_meter_gets_exactly_the_configured_attempts(monkeypatch):
    monkeypatch.setattr(settings.modbus, "timeout_seconds", 0.1)
    monkeypatch.setattr(settings.modbus, "retry_delay_seconds", 0.01)
    simulator = PAC3200Simulator()
    simulator.mode = "hang"
    await simulator.start()
    try:
        meter = MeterConfig(id=1, name="hung", ip_address="127.0.0.1",
                            modbus_port=simulator.port, contracted_power_kw=10)
        assert await read_power_safe(meter) is None
    finally:
        await simulator.stop()
    assert simulator.requests == settings.modbus.retries
