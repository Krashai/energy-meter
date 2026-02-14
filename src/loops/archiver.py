"""
Archiver Loop - 15-minute energy counter recording for billing.

This module implements the billing data collection loop that:
1. Runs exactly at 15-minute clock boundaries (xx:00, xx:15, xx:30, xx:45)
2. Reads energy counters from all PAC3200 meters
3. Saves measurements to TimescaleDB for billing and reporting

The data collected here is used for:
- Energy cost calculations
- KPI analysis
- Shift reports
- Billing verification
"""

import asyncio
from datetime import datetime, timezone, timedelta
from typing import Optional

from asyncpg import Pool

from src.config import settings
from src.logging_config import get_logger
from src.models import MeterConfig, EnergyReading, Measurement, SystemEvent, SystemEventType, EventSeverity
from src.modbus.client import read_energy_safe
from src.database.repository import MeterRepository, MeasurementRepository, EventRepository
from src.notifications.dispatcher import NotificationDispatcher

logger = get_logger(__name__)


def get_next_quarter_time(now: Optional[datetime] = None) -> datetime:
    """
    Calculate the next 15-minute boundary.
    
    Returns the next time that is exactly on a quarter hour:
    xx:00, xx:15, xx:30, or xx:45
    
    Args:
        now: Current time (defaults to UTC now)
        
    Returns:
        Next 15-minute boundary
    """
    if now is None:
        now = datetime.now(timezone.utc)
    
    # Calculate minutes until next quarter
    current_minute = now.minute
    minutes_past_quarter = current_minute % 15
    
    if minutes_past_quarter == 0 and now.second == 0 and now.microsecond == 0:
        # Already at exact quarter boundary
        return now
    
    minutes_to_next = 15 - minutes_past_quarter
    
    # Calculate next quarter time
    next_quarter = now.replace(
        minute=(current_minute // 15 * 15 + 15) % 60,
        second=0,
        microsecond=0
    )
    
    # Handle hour rollover
    if next_quarter.minute < current_minute:
        next_quarter = next_quarter + timedelta(hours=1)
    
    return next_quarter


async def wait_until_next_quarter() -> datetime:
    """
    Sleep until the next 15-minute boundary.
    
    This ensures the archiver loop runs at exactly:
    - xx:00:00
    - xx:15:00
    - xx:30:00
    - xx:45:00
    
    Returns:
        The target quarter time that was reached
    """
    now = datetime.now(timezone.utc)
    next_quarter = get_next_quarter_time(now)
    
    wait_seconds = (next_quarter - now).total_seconds()
    
    if wait_seconds > 0:
        logger.debug(
            "archiver_waiting",
            next_quarter=next_quarter.isoformat(),
            wait_seconds=round(wait_seconds, 2)
        )
        await asyncio.sleep(wait_seconds)
    
    return next_quarter


async def calculate_avg_power(
    current_reading: EnergyReading,
    previous_reading: Optional[Measurement],
) -> Optional[float]:
    """
    Calculate average power over the 15-minute interval.
    
    Power = (Energy_current - Energy_previous) / time_hours
    
    Args:
        current_reading: Current energy counter reading
        previous_reading: Previous measurement (15 min ago)
        
    Returns:
        Average power in kW, or None if cannot calculate
    """
    if previous_reading is None:
        return None
    
    # Calculate energy delta
    energy_delta = current_reading.active_energy_import_kwh - previous_reading.active_energy_import_kwh
    
    # Time delta should be ~15 minutes
    time_delta = current_reading.timestamp - previous_reading.time
    time_hours = time_delta.total_seconds() / 3600
    
    if time_hours <= 0:
        return None
    
    # Average power = Energy / Time
    avg_power = energy_delta / time_hours
    
    # Sanity check: power should be positive and reasonable
    if avg_power < 0:
        logger.warning(
            "negative_power_calculated",
            meter_id=current_reading.meter_id,
            energy_delta=energy_delta,
            prev_kwh=previous_reading.active_energy_import_kwh,
            curr_kwh=current_reading.active_energy_import_kwh
        )
        return max(0, avg_power)  # Clamp to 0
    
    return avg_power


async def process_meter_archive(
    meter: MeterConfig,
    timestamp: datetime,
    measurement_repo: MeasurementRepository,
    event_repo: EventRepository,
    dispatcher: NotificationDispatcher,
) -> bool:
    """
    Process a single meter for archiving.
    
    Args:
        meter: Meter configuration
        timestamp: Recording timestamp
        measurement_repo: Repository for measurements
        event_repo: Repository for system events
        dispatcher: Notification dispatcher
        
    Returns:
        True if successful, False otherwise
    """
    # Read energy counters
    reading = await read_energy_safe(meter)
    
    if reading is None:
        logger.error("archive_read_failed", meter_name=meter.name)
        # Log communication loss event if not already logged
        last_event = await event_repo.get_last_event_by_type(meter.id, SystemEventType.COMM_LOST)
        
        # Only log if last event was RESTORED or if no event exists
        last_restored = await event_repo.get_last_event_by_type(meter.id, SystemEventType.COMM_RESTORED)
        
        if not last_event or (last_restored and last_restored['time'] > last_event['time']):
            msg = f"Utrata komunikacji z licznikiem {meter.name} podczas cyklu archiwizacji."
            await event_repo.save_event(SystemEvent(
                source_type="METER",
                source_id=meter.id,
                event_type=SystemEventType.COMM_LOST,
                severity=EventSeverity.CRITICAL,
                message=msg
            ))
            
            # Send notification about critical communication loss
            if dispatcher:
                from src.models import AlertEvent, AlertType
                # Create a pseudo-alert event for the dispatcher
                pseudo_alert = AlertEvent(
                    meter_id=meter.id,
                    meter_name=meter.name,
                    current_power_kw=0,
                    forecast_energy_kwh=0,
                    contracted_limit_kw=0,
                    alert_type=AlertType.CRITICAL,
                )
                # Overwrite the message for the dispatcher to be more specific
                # This requires a small trick since dispatcher uses format_message()
                # but we can just use the telegram/email direct calls or simple dispatcher call
                await dispatcher._send_telegram(AlertEvent(
                    meter_id=meter.id,
                    meter_name=meter.name,
                    current_power_kw=0,
                    forecast_energy_kwh=0,
                    contracted_limit_kw=0,
                    alert_type=AlertType.CRITICAL
                )) # This is a simplification, ideally dispatcher should have a generic send method
        return False
    
    # Check if we are restoring communication
    last_lost = await event_repo.get_last_event_by_type(meter.id, SystemEventType.COMM_LOST)
    last_restored = await event_repo.get_last_event_by_type(meter.id, SystemEventType.COMM_RESTORED)
    
    if last_lost and (not last_restored or last_lost['time'] > last_restored['time']):
        # Communication restored!
        duration = int((datetime.now(timezone.utc) - last_lost['time']).total_seconds())
        await event_repo.save_event(SystemEvent(
            source_type="METER",
            source_id=meter.id,
            event_type=SystemEventType.COMM_RESTORED,
            severity=EventSeverity.INFO,
            message=f"Przywrócono komunikację z licznikiem {meter.name} po {duration // 60} minutach.",
            duration_sec=duration
        ))

    # Get previous measurement for power calculation
    previous = await measurement_repo.get_last_measurement(meter.id)
    
    # Calculate average power
    avg_power = await calculate_avg_power(reading, previous)
    
    # Get REAL PEAK power from fast loop readings in the last 15 minutes
    window_start = timestamp - timedelta(minutes=15)
    max_power = await measurement_repo.get_max_power_in_window(meter.id, window_start, timestamp)
    
    # If no peak found (e.g. fast loop inactive), fallback to avg_power
    if max_power is None:
        max_power = avg_power
    
    # Create measurement record
    measurement = Measurement(
        time=timestamp,
        meter_id=meter.id,
        active_energy_import_kwh=reading.active_energy_import_kwh,
        reactive_energy_ind_kvarh=reading.reactive_energy_ind_kvarh,
        reactive_energy_cap_kvarh=reading.reactive_energy_cap_kvarh,
        avg_power_15min_kw=avg_power,
        max_power_15min_kw=max_power,
    )
    
    # Save to database
    await measurement_repo.save_measurement(measurement)
    
    logger.info(
        "measurement_archived",
        meter_name=meter.name,
        active_kwh=reading.active_energy_import_kwh,
        avg_power_kw=avg_power,
        max_power_kw=max_power
    )
    
    return True


async def archiver_loop(pool: Pool) -> None:
    """
    Main Archiver loop - records 15-minute billing data.
    
    Runs at exact 15-minute clock boundaries, dynamically fetching the
    list of active meters on each cycle.
    
    Args:
        pool: Database connection pool
    """
    logger.info(
        "archiver_starting",
        interval_minutes=settings.archiver.interval_minutes
    )
    
    measurement_repo = MeasurementRepository(pool)
    meter_repo = MeterRepository(pool)
    event_repo = EventRepository(pool)
    dispatcher = NotificationDispatcher(pool)
    
    while True:
        try:
            # Wait for next 15-minute boundary
            timestamp = await wait_until_next_quarter()
            
            logger.info("archiver_cycle_start", timestamp=timestamp.isoformat())
            
            # Fetch active meters on each cycle
            meters = await meter_repo.get_active_meters()
            if not meters:
                logger.warning("archiver_no_active_meters")
                # Small sleep to avoid tight loop if we hit exactly on the boundary
                await asyncio.sleep(1)
                continue
            
            # Process all meters in parallel
            tasks = [
                process_meter_archive(meter, timestamp, measurement_repo, event_repo, dispatcher)
                for meter in meters
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Log summary
            successful = sum(1 for r in results if r is True)
            failed = sum(1 for r in results if r is False or isinstance(r, Exception))
            
            logger.info(
                "archiver_cycle_complete",
                timestamp=timestamp.isoformat(),
                meters_processed=len(meters),
                successful=successful,
                failed=failed
            )
            
            # Log any exceptions
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(
                        "archiver_meter_exception",
                        meter_name=meters[i].name,
                        error=str(result)
                    )
            
            # Small sleep to avoid tight loop if we hit exactly on the boundary
            await asyncio.sleep(1)
            
        except Exception as e:
            logger.error("archiver_loop_error", error=str(e))
            # Wait before retrying
            await asyncio.sleep(60)
