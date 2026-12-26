"""Alerts could not be e-mailed with the README settings: port 587 expects STARTTLS,
but the client opened a TLS connection straight away and the handshake failed."""

import pytest

from src.config import settings
from src.models import AlertEvent
from src.notifications import email as email_module


@pytest.mark.parametrize("port, use_tls, implicit, starttls", [
    (587, True, False, True),
    (465, True, True, False),
    (25, False, False, False),
])
async def test_tls_mode_follows_the_port(monkeypatch, port, use_tls, implicit, starttls):
    calls = []

    async def fake_send(message, **kwargs):
        calls.append(kwargs)

    monkeypatch.setattr(email_module.aiosmtplib, "send", fake_send)
    for name, value in {"host": "smtp.example.com", "port": port, "user": "u", "password": "p",
                        "use_tls": use_tls}.items():
        monkeypatch.setattr(settings.email, name, value)

    alert = AlertEvent(meter_id=1, meter_name="M", current_power_kw=1, forecast_energy_kwh=1,
                       contracted_limit_kw=1, alert_type="WARNING")
    assert await email_module.send_email_alert(alert, recipients=["a@example.com"]) is True
    assert calls[0]["use_tls"] is implicit
    assert calls[0]["start_tls"] is starttls
