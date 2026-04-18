"""
Telegram notification service for Power Guard alerts.

Uses python-telegram-bot for async message sending.
"""

from telegram import Bot
from telegram.error import TelegramError

from src.config import settings
from src.logging_config import get_logger
from src.models import AlertEvent

logger = get_logger(__name__)


async def send_telegram_alert(alert: AlertEvent) -> bool:
    """
    Send Power Guard alert via Telegram.
    
    Args:
        alert: Alert event to send
        
    Returns:
        True if message sent successfully, False otherwise
    """
    if not settings.telegram.is_configured:
        logger.warning("telegram_not_configured", alert_id=alert.id)
        return False
    
    try:
        bot = Bot(token=settings.telegram.bot_token)
        
        emoji = "⚠️" if alert.alert_type.value == "WARNING" else "🚨"
        remaining = alert.time_remaining_seconds
        remaining_str = (
            f"{remaining // 60}m {remaining % 60}s" if remaining is not None else "N/A"
        )

        message = f"""
{emoji} *POWER GUARD {alert.alert_type.value}*

*Licznik:* `{alert.meter_name}`
*Czas:* `{alert.time.strftime('%Y-%m-%d %H:%M:%S')}`

📊 *Dane:*
├ Moc aktualna: *{alert.current_power_kw:.1f} kW*
├ Prognoza: *{alert.forecast_energy_kwh:.2f} kWh*
├ Limit: *{alert.contracted_limit_kw:.1f} kW*
└ Do końca okna: *{remaining_str}*

❗ _Wymagana reakcja!_
"""
        
        await bot.send_message(
            chat_id=settings.telegram.chat_id,
            text=message,
            parse_mode="Markdown",
        )
        
        logger.info(
            "telegram_alert_sent",
            alert_id=alert.id,
            meter_name=alert.meter_name,
            chat_id=settings.telegram.chat_id
        )
        return True
        
    except TelegramError as e:
        logger.error(
            "telegram_alert_failed",
            alert_id=alert.id,
            meter_name=alert.meter_name,
            error=str(e)
        )
        return False
    except Exception as e:
        logger.error(
            "telegram_alert_error",
            alert_id=alert.id,
            error=str(e)
        )
        return False


async def send_telegram_message(message: str) -> bool:
    """
    Send a generic message via Telegram.
    
    Useful for status updates, startup notifications, etc.
    
    Args:
        message: Text message to send
        
    Returns:
        True if sent successfully
    """
    if not settings.telegram.is_configured:
        return False
    
    try:
        bot = Bot(token=settings.telegram.bot_token)
        await bot.send_message(
            chat_id=settings.telegram.chat_id,
            text=message,
            parse_mode="Markdown",
        )
        return True
    except Exception as e:
        logger.error("telegram_message_failed", error=str(e))
        return False
