"""SMTP_FROM from .env (documented in the README) was ignored."""

from src.config import EmailSettings


def test_smtp_from_is_read_from_environment(monkeypatch):
    monkeypatch.setenv("SMTP_FROM", "EnergyGuard <alerts@example.com>")
    assert EmailSettings().from_address == "EnergyGuard <alerts@example.com>"
