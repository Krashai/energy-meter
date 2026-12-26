"""Reading a (simulated) meter over real TCP, including meters that misbehave."""

import pytest
import pytest_asyncio

from src.config import settings
from src.modbus.client import read_energy_safe, read_power_safe
from src.models import MeterConfig
from tests.pac3200_simulator import PAC3200Simulator


@pytest_asyncio.fixture
async def simulator(monkeypatch):
    monkeypatch.setattr(settings.modbus, "timeout_seconds", 0.2)
    monkeypatch.setattr(settings.modbus, "retry_delay_seconds", 0.01)
    sim = PAC3200Simulator()
    await sim.start()
    yield sim
    await sim.stop()


def meter(sim: PAC3200Simulator) -> MeterConfig:
    return MeterConfig(id=1, name="sim", ip_address="127.0.0.1", modbus_port=sim.port,
                       contracted_power_kw=100)


async def test_healthy_meter(simulator):
    power = await read_power_safe(meter(simulator))
    assert power.active_power_kw == pytest.approx(50.0)
    assert power.voltage_l3_n == pytest.approx(229.0)
    assert power.thd_current_l3 == pytest.approx(5.2, abs=1e-6)
    energy = await read_energy_safe(meter(simulator))
    assert energy.active_energy_import_kwh == pytest.approx(1000.0)
    assert energy.reactive_energy_ind_kvarh == pytest.approx(200.0)
    assert energy.reactive_energy_cap_kvarh == pytest.approx(10.0)


@pytest.mark.parametrize("mode", ["exception", "truncate", "hang"])
async def test_faulty_meter_gives_no_reading_and_recovers(simulator, mode):
    simulator.mode = mode
    assert await read_power_safe(meter(simulator)) is None
    assert await read_energy_safe(meter(simulator)) is None
    simulator.mode = "ok"
    assert (await read_power_safe(meter(simulator))).active_power_kw == pytest.approx(50.0)


async def test_unreachable_meter_gives_no_reading(simulator):
    config = meter(simulator)
    await simulator.stop()
    assert await read_power_safe(config) is None
