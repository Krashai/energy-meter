"""A mail server that accepts the connection and then stays silent held up the readings of
every meter for a minute."""

import asyncio
import time

from src.config import settings
from src.models import AlertEvent
from src.notifications import dispatcher as dispatcher_module


async def test_dispatch_returns_before_the_mail_is_sent(admin_client, test_db_pool, monkeypatch):
    release = asyncio.Event()

    async def slow_mail(alert):
        await release.wait()
        return True

    monkeypatch.setattr(dispatcher_module, "send_email_alert", slow_mail)
    for name in ("host", "user", "password"):
        monkeypatch.setattr(settings.email, name, "x")
    meter = (await admin_client.post("/meters", json={
        "name": "smtp", "ip_address": "10.9.13.1", "contracted_power_kw": 10})).json()["id"]
    alert = AlertEvent(meter_id=meter, meter_name="smtp", current_power_kw=1, forecast_energy_kwh=1,
                       contracted_limit_kw=1, alert_type="WARNING")
    try:
        began = time.monotonic()
        await asyncio.wait_for(
            dispatcher_module.NotificationDispatcher(test_db_pool).dispatch(alert), 5)
        assert time.monotonic() - began < 1
        query = "SELECT notified_email FROM power_guard_alerts WHERE id = $1"
        assert await test_db_pool.fetchval(query, alert.id) is False  # saved, not sent yet
        release.set()
        await asyncio.gather(*dispatcher_module._deliveries)
        assert await test_db_pool.fetchval(query, alert.id) is True
    finally:
        release.set()
        await admin_client.delete(f"/meters/{meter}")
