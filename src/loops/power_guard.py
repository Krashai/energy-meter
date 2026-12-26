"""
Power Guard Loop - Real-time power monitoring and alarm system.

This module implements the fast polling loop (15-30s) that:
1. Reads instantaneous power from all PAC3200 meters
2. Calculates energy forecast for current 15-minute billing window
3. Triggers alerts if forecast exceeds contracted power limit

The algorithm protects against penalties for exceeding contracted power.
"""

import asyncio
from datetime import datetime, timedelta, timezone

from asyncpg import Pool

from src.config import settings
from src.database.repository import MeasurementRepository, MeterRepository
from src.logging_config import get_logger
from src.modbus.client import read_power_safe
from src.models import (
    AlertEvent,
    AlertType,
    MeterConfig,
    PowerForecast,
)
from src.notifications.dispatcher import NotificationDispatcher

logger = get_logger(__name__)


def get_billing_window_start(now: datetime | None = None) -> datetime:
    """
    Calculate the start of the current 15-minute billing window.

    The billing windows are aligned to clock quarters:
    - xx:00:00 to xx:14:59
    - xx:15:00 to xx:29:59
    - xx:30:00 to xx:44:59
    - xx:45:00 to xx:59:59

    Args:
        now: Current time (defaults to UTC now)

    Returns:
        Start of current 15-minute window
    """
    if now is None:
        now = datetime.now(timezone.utc)

    # Round down to nearest 15-minute boundary
    minute_in_quarter = now.minute % 15
    window_start = now.replace(
        minute=now.minute - minute_in_quarter,
        second=0,
        microsecond=0
    )
    return window_start


def get_billing_window_end(now: datetime | None = None) -> datetime:
    """
    Calculate the end of the current 15-minute billing window.

    Args:
        now: Current time (defaults to UTC now)

    Returns:
        End of current 15-minute window
    """
    window_start = get_billing_window_start(now)
    return window_start + timedelta(minutes=15)


def calculate_time_remaining(now: datetime | None = None) -> int:
    """
    Calculate seconds remaining in current billing window.

    Args:
        now: Current time (defaults to UTC now)

    Returns:
        Seconds until window end
    """
    if now is None:
        now = datetime.now(timezone.utc)

    window_end = get_billing_window_end(now)
    remaining = (window_end - now).total_seconds()
    return max(0, int(remaining))


def calculate_forecast(
    current_power_kw: float,
    energy_used_kwh: float,
    time_remaining_seconds: int,
) -> float:
    """
    Calculate energy forecast for the billing window.

    Formula: E_forecast = E_used + (P_current × t_remaining)

    This assumes constant power for the remainder of the window,
    which is a conservative estimate for alarm purposes.

    Args:
        current_power_kw: Current instantaneous power in kW
        energy_used_kwh: Energy already consumed in window (kWh)
        time_remaining_seconds: Seconds until window end

    Returns:
        Forecasted total energy for the window in kWh
    """
    time_remaining_hours = time_remaining_seconds / 3600.0
    forecast_remaining = current_power_kw * time_remaining_hours
    return energy_used_kwh + forecast_remaining


def determine_alert_type(
    forecast_kwh: float,
    limit_kw: float,
) -> AlertType | None:
    """
    Determine if an alert should be triggered based on forecast.

    The contracted power (kW) is compared against the 15-minute average.
    Since we're forecasting kWh for 15 minutes (0.25 hours), we need to
    convert back to average power: avg_power = kWh / 0.25 hours = kWh × 4

    Args:
        forecast_kwh: Forecasted energy for the billing window
        limit_kw: Contracted power limit in kW

    Returns:
        AlertType if threshold exceeded, None otherwise
    """
    # Convert 15-min energy to average power
    forecast_avg_power_kw = forecast_kwh * 4  # kWh × 4 = kW average

    # Calculate usage ratio
    usage_ratio = forecast_avg_power_kw / limit_kw if limit_kw > 0 else 0

    if usage_ratio >= settings.power_guard.critical_threshold:
        return AlertType.CRITICAL
    elif usage_ratio >= settings.power_guard.warning_threshold:
        return AlertType.WARNING

    return None


async def process_meter(
    meter: MeterConfig,
    meter_repo: MeterRepository,
    measurement_repo: MeasurementRepository,
    dispatcher: NotificationDispatcher,
) -> PowerForecast | None:
    """
    Process a single meter: read power, calculate forecast, trigger alert if needed.

    Args:
        meter: Meter configuration
        meter_repo: Repository for meter operations
        measurement_repo: Repository for measurement operations
        dispatcher: Notification dispatcher

    Returns:
        PowerForecast if reading successful, None otherwise
    """
    # Read current power
    reading = await read_power_safe(meter)

    if reading is None:
        logger.warning("power_reading_failed", meter_name=meter.name)
        # Update connection status with error
        await meter_repo.update_meter_status(meter.id, last_error="Błąd połączenia / Timeout Modbus")
        return None

    # Update connection status as successful
    await meter_repo.update_meter_status(meter.id, last_error=None)

    # Save power reading for later energy calculation
    await measurement_repo.save_power_reading(reading)

    now = datetime.now(timezone.utc)
    window_start = get_billing_window_start(now)
    time_remaining = calculate_time_remaining(now)

    # Calculate energy used so far in this window
    energy_used = await measurement_repo.calculate_energy_in_window(
        meter_id=meter.id,
        window_start=window_start,
    )

    # Calculate forecast
    forecast_energy = calculate_forecast(
        current_power_kw=reading.active_power_kw,
        energy_used_kwh=energy_used,
        time_remaining_seconds=time_remaining,
    )

    # Determine if alert needed
    alert_type = determine_alert_type(
        forecast_kwh=forecast_energy,
        limit_kw=meter.contracted_power_kw,
    )

    # Build forecast result
    usage_percent = (forecast_energy * 4 / meter.contracted_power_kw * 100) if meter.contracted_power_kw > 0 else 0

    forecast = PowerForecast(
        meter_id=meter.id,
        meter_name=meter.name,
        current_power_kw=reading.active_power_kw,
        energy_used_kwh=energy_used,
        time_remaining_seconds=time_remaining,
        forecast_energy_kwh=forecast_energy,
        contracted_limit_kw=meter.contracted_power_kw,
        usage_percent=usage_percent,
        alert_type=alert_type,
    )

    # Dispatch alert if needed
    if forecast.needs_alert:
        alert = AlertEvent(
            meter_id=meter.id,
            meter_name=meter.name,
            current_power_kw=reading.active_power_kw,
            forecast_energy_kwh=forecast_energy,
            contracted_limit_kw=meter.contracted_power_kw,
            time_remaining_seconds=time_remaining,
            alert_type=alert_type,
        )
        await dispatcher.dispatch(alert)

    logger.debug(
        "power_guard_processed",
        meter_name=meter.name,
        power_kw=reading.active_power_kw,
        forecast_kwh=forecast_energy,
        usage_percent=usage_percent,
        alert=alert_type.value if alert_type else None
    )

    return forecast


async def power_guard_loop(pool: Pool) -> None:
    """
    Main Power Guard loop - monitors power in real-time.

    Runs indefinitely, polling all meters every POWER_GUARD_INTERVAL seconds.
    It dynamically fetches the list of active meters on each cycle.

    Args:
        pool: Database connection pool
    """
    logger.info(
        "power_guard_starting",
        interval_seconds=settings.power_guard.interval_seconds
    )

    measurement_repo = MeasurementRepository(pool)
    meter_repo = MeterRepository(pool)
    dispatcher = NotificationDispatcher(pool)

    while True:
        loop_start = asyncio.get_event_loop().time()

        try:
            # Fetch active meters on each cycle to allow dynamic configuration
            meters = await meter_repo.get_active_meters()
            if not meters:
                logger.warning("power_guard_no_active_meters")
                await asyncio.sleep(settings.power_guard.interval_seconds)
                continue

            # Process all meters in parallel
            tasks = [
                process_meter(meter, meter_repo, measurement_repo, dispatcher)
                for meter in meters
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Log summary
            successful = sum(1 for r in results if r is not None and not isinstance(r, Exception))
            failed = len(results) - successful

            logger.info(
                "power_guard_cycle_complete",
                meters_processed=len(meters),
                successful=successful,
                failed=failed
            )

            # Without this a meter that fails on every cycle leaves no trace of the reason
            for meter, result in zip(meters, results):
                if isinstance(result, Exception):
                    logger.error("power_guard_meter_exception", meter_name=meter.name, error=str(result))

        except Exception as e:
            logger.error("power_guard_loop_error", error=str(e), exc_info=True)

        # Calculate sleep time to maintain consistent interval
        elapsed = asyncio.get_event_loop().time() - loop_start
        sleep_time = max(0, settings.power_guard.interval_seconds - elapsed)

        if sleep_time > 0:
            await asyncio.sleep(sleep_time)
