"""
Email notification service for Power Guard alerts.

Uses aiosmtplib for async email sending.
"""

from email.message import EmailMessage
from html import escape
from typing import Optional

import aiosmtplib

from src.config import settings
from src.logging_config import get_logger
from src.models import AlertEvent

logger = get_logger(__name__)


async def send_email_alert(
    alert: AlertEvent,
    recipients: Optional[list[str]] = None,
) -> bool:
    """
    Send Power Guard alert via email.
    
    Args:
        alert: Alert event to send
        recipients: Optional override for recipient list
        
    Returns:
        True if email sent successfully, False otherwise
    """
    if not settings.email.is_configured:
        logger.warning("email_not_configured", alert_id=alert.id)
        return False
    
    # Use provided recipients or default from settings
    to_addresses = recipients or settings.alerts.recipients_list
    if not to_addresses:
        logger.warning("no_email_recipients", alert_id=alert.id)
        return False
    
    try:
        # Build email message
        message = EmailMessage()
        message["From"] = settings.email.from_address or settings.email.user
        message["To"] = ", ".join(to_addresses)
        message["Subject"] = f"[POWER GUARD {alert.alert_type.value}] {" ".join(alert.meter_name.split())}"
        
        remaining = alert.time_remaining_seconds
        remaining_str = (
            f"{remaining // 60} min {remaining % 60} s" if remaining is not None else "N/A"
        )

        # Plain text body
        body = f"""
POWER GUARD ALERT - {alert.alert_type.value}
{'=' * 50}

Licznik: {alert.meter_name}
Czas: {alert.time.strftime('%Y-%m-%d %H:%M:%S')}

Moc aktualna: {alert.current_power_kw:.1f} kW
Prognoza energii: {alert.forecast_energy_kwh:.2f} kWh
Limit umowny: {alert.contracted_limit_kw:.1f} kW

Czas do końca okna rozliczeniowego: {remaining_str}

{'!' * 50}
WYMAGANA NATYCHMIASTOWA REAKCJA!
{'!' * 50}

---
Wiadomość wygenerowana automatycznie przez Energy Monitor.
"""
        message.set_content(body)
        
        # HTML version
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; }}
        .alert-box {{ 
            padding: 20px; 
            border-radius: 8px; 
            background-color: {'#FFF3CD' if alert.alert_type.value == 'WARNING' else '#F8D7DA'}; 
            border: 1px solid {'#FFECB5' if alert.alert_type.value == 'WARNING' else '#F5C6CB'};
        }}
        .alert-header {{ 
            color: {'#856404' if alert.alert_type.value == 'WARNING' else '#721C24'}; 
            font-size: 24px; 
            margin-bottom: 20px; 
        }}
        .meter-info {{ margin: 10px 0; }}
        .value-label {{ font-weight: bold; color: #333; }}
        .value {{ font-size: 18px; color: #000; }}
        .warning {{ color: #856404; }}
        .critical {{ color: #721C24; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="alert-box">
        <h1 class="alert-header">⚠️ POWER GUARD {alert.alert_type.value}</h1>
        
        <div class="meter-info">
            <span class="value-label">Licznik:</span>
            <span class="value">{escape(alert.meter_name)}</span>
        </div>
        
        <div class="meter-info">
            <span class="value-label">Czas:</span>
            <span class="value">{alert.time.strftime('%Y-%m-%d %H:%M:%S')}</span>
        </div>
        
        <hr>
        
        <div class="meter-info">
            <span class="value-label">Moc aktualna:</span>
            <span class="value {'critical' if alert.alert_type.value == 'CRITICAL' else 'warning'}">{alert.current_power_kw:.1f} kW</span>
        </div>
        
        <div class="meter-info">
            <span class="value-label">Prognoza energii:</span>
            <span class="value">{alert.forecast_energy_kwh:.2f} kWh</span>
        </div>
        
        <div class="meter-info">
            <span class="value-label">Limit umowny:</span>
            <span class="value">{alert.contracted_limit_kw:.1f} kW</span>
        </div>
        
        <div class="meter-info">
            <span class="value-label">Czas do końca okna:</span>
            <span class="value">{remaining_str}</span>
        </div>
        
        <hr>
        
        <p style="font-size: 14px; color: #666; margin-top: 20px;">
            Wiadomość wygenerowana automatycznie przez Energy Monitor.
        </p>
    </div>
</body>
</html>
"""
        message.add_alternative(html_body, subtype="html")
        
        # Send email. Port 465 is TLS from the first byte; others upgrade with STARTTLS.
        implicit_tls = settings.email.use_tls and settings.email.port == 465
        await aiosmtplib.send(
            message,
            hostname=settings.email.host,
            port=settings.email.port,
            username=settings.email.user,
            password=settings.email.password,
            use_tls=implicit_tls,
            start_tls=settings.email.use_tls and not implicit_tls,
            timeout=15,
        )
        
        logger.info(
            "email_alert_sent",
            alert_id=alert.id,
            meter_name=alert.meter_name,
            recipients=to_addresses
        )
        return True
        
    except Exception as e:
        logger.error(
            "email_alert_failed",
            alert_id=alert.id,
            meter_name=alert.meter_name,
            error=str(e)
        )
        return False
