"""A line break in a meter name stopped every alert e-mail about it, and HTML in the name
was put into the message as markup."""

from src.config import settings
from src.models import AlertEvent
from src.notifications import email as email_module


async def test_any_meter_name_can_be_mailed(monkeypatch):
    sent = []

    async def fake_send(message, **kwargs):
        sent.append(message)

    monkeypatch.setattr(email_module.aiosmtplib, "send", fake_send)
    for name in ("host", "user", "password"):
        monkeypatch.setattr(settings.email, name, "x@example.com")
    alert = AlertEvent(meter_id=1, meter_name="Hala A\n<b>x</b>", current_power_kw=1,
                       forecast_energy_kwh=1, contracted_limit_kw=1, alert_type="WARNING")
    assert await email_module.send_email_alert(alert, recipients=["a@example.com"]) is True
    assert sent[0]["Subject"] == "[POWER GUARD WARNING] Hala A <b>x</b>"
    html = sent[0].get_body(("html",)).get_content()
    assert "<b>x</b>" not in html and "&lt;b&gt;x&lt;/b&gt;" in html
