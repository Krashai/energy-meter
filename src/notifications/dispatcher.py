"""
Notification dispatcher for Power Guard alerts.

Coordinates sending alerts through multiple channels (email, Telegram)
with deduplication and rate limiting.
"""

import asyncio
from collections.abc import Coroutine
from datetime import datetime, timezone
from typing import Any

from asyncpg import Pool

from src.config import settings
from src.logging_config import get_logger
from src.models import AlertEvent, AlertType
from src.database.repository import AlertRepository
from src.notifications.email import send_email_alert
from src.notifications.telegram import send_telegram_alert

logger = get_logger(__name__)

# Deliveries in progress. The event loop keeps only weak references to tasks.
_deliveries: set[asyncio.Task] = set()


def _deliver_in_background(coro: Coroutine[Any, Any, None]) -> None:
    """Send without making the measurement loops wait for a slow or dead server."""
    task = asyncio.create_task(coro)
    _deliveries.add(task)
    task.add_done_callback(_deliveries.discard)


async def wait_for_deliveries() -> None:
    """Let a short-lived script finish sending before its event loop closes."""
    await asyncio.gather(*_deliveries, return_exceptions=True)


class NotificationDispatcher:
    """
    Dispatches Power Guard alerts to configured notification channels.
    
    Features:
    - Multi-channel delivery (Email + Telegram)
    - Alert deduplication (prevents spam)
    - Database logging
    - Async parallel sending
    """
    
    def __init__(self, pool: Pool):
        """
        Initialize dispatcher with database pool.
        
        Args:
            pool: asyncpg connection pool
        """
        self.pool = pool
        self.alert_repo = AlertRepository(pool)
        self._cooldown_minutes = 5  # Minimum time between same alerts
    
    async def dispatch(self, alert: AlertEvent) -> None:
        """
        Process and dispatch an alert through all configured channels.
        
        Args:
            alert: Alert event to dispatch
        """
        # Check for recent duplicate
        if await self._is_duplicate(alert):
            logger.debug(
                "alert_deduplicated",
                meter_id=alert.meter_id,
                alert_type=alert.alert_type.value
            )
            return
        
        # Save alert to database first
        alert_id = await self.alert_repo.save_alert(alert)
        alert.id = alert_id
        _deliver_in_background(self._deliver(alert))

    async def _deliver(self, alert: AlertEvent) -> None:
        """Send a saved alert through all channels and record the outcome."""
        # Send notifications in parallel
        email_task = self._send_email(alert)
        telegram_task = self._send_telegram(alert)
        
        email_sent, telegram_sent = await asyncio.gather(
            email_task, 
            telegram_task,
            return_exceptions=True
        )
        
        # Handle exceptions
        if isinstance(email_sent, Exception):
            logger.error("email_dispatch_error", error=str(email_sent))
            email_sent = False
        if isinstance(telegram_sent, Exception):
            logger.error("telegram_dispatch_error", error=str(telegram_sent))
            telegram_sent = False
        
        # Update notification status in database
        await self.alert_repo.update_notification_status(
            alert_id=alert.id,
            notified_email=email_sent,
            notified_telegram=telegram_sent,
        )
        
        logger.info(
            "alert_dispatched",
            alert_id=alert.id,
            meter_name=alert.meter_name,
            alert_type=alert.alert_type.value,
            email_sent=email_sent,
            telegram_sent=telegram_sent
        )
    
    async def _is_duplicate(self, alert: AlertEvent) -> bool:
        """Check if similar alert was recently sent."""
        return await self.alert_repo.check_recent_alert_exists(
            meter_id=alert.meter_id,
            alert_type=alert.alert_type,
            within_minutes=self._cooldown_minutes,
        )
    
    async def _send_email(self, alert: AlertEvent) -> bool:
        """Send alert via email."""
        if not settings.email.is_configured:
            return False
        return await send_email_alert(alert)
    
    async def _send_telegram(self, alert: AlertEvent) -> bool:
        """Send alert via Telegram."""
        if not settings.telegram.is_configured:
            return False
        return await send_telegram_alert(alert)
    
    async def send_startup_notification(self, meter_count: int) -> None:
        """Send notification when Energy Monitor starts."""
        message = f"""
✅ *System Energy Monitor uruchomiony*

Aktywnych liczników: *{meter_count}*
Czas: `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC`

_Power Guard i Archiwizacja uruchomione._
"""
        if settings.telegram.is_configured:
            from src.notifications.telegram import send_telegram_message
            await send_telegram_message(message)

    async def send_comm_lost_notification(self, meter_id: int, meter_name: str) -> None:
        """
        Send a notification about a meter communication loss.

        Deduplicated against the AlertRepository cooldown window so that a
        long outage does not spam the channels on every archiver cycle.
        Uses the dedicated COMM_LOST alert type, separate from power-guard alerts.
        """
        if await self.alert_repo.check_recent_alert_exists(
            meter_id=meter_id,
            alert_type=AlertType.COMM_LOST,
            within_minutes=self._cooldown_minutes,
        ):
            logger.debug("comm_lost_notification_deduplicated", meter_id=meter_id)
            return

        # Save a COMM_LOST record so the next call within cooldown window is deduplicated.
        comm_alert = AlertEvent(
            meter_id=meter_id,
            meter_name=meter_name,
            current_power_kw=0.0,
            forecast_energy_kwh=0.0,
            contracted_limit_kw=0.0,
            alert_type=AlertType.COMM_LOST,
        )
        await self.alert_repo.save_alert(comm_alert)

        message = (
            f"🚨 *Utrata komunikacji*\n\n"
            f"Licznik: *{meter_name}* (ID {meter_id})\n"
            f"Czas: `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC`"
        )
        if settings.telegram.is_configured:
            from src.notifications.telegram import send_telegram_message
            _deliver_in_background(send_telegram_message(message))  # logs its own errors
