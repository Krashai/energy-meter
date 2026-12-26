"""Without AUTH_SECRET_KEY tokens were signed with a key published in the repository, so
anyone could make an administrator's token."""

import pytest

from src.config import _PUBLIC_JWT_SECRET, get_settings


@pytest.mark.parametrize("configured", [None, "", _PUBLIC_JWT_SECRET])
def test_public_or_missing_key_is_replaced_by_a_random_one(monkeypatch, configured):
    if configured is None:
        monkeypatch.delenv("AUTH_SECRET_KEY", raising=False)
    else:
        monkeypatch.setenv("AUTH_SECRET_KEY", configured)
    first, second = (get_settings.__wrapped__().auth.secret_key for _ in range(2))
    assert len(first) >= 43 and first != _PUBLIC_JWT_SECRET
    assert first != second


def test_own_key_is_used(monkeypatch):
    monkeypatch.setenv("AUTH_SECRET_KEY", "k" * 40)
    assert get_settings.__wrapped__().auth.secret_key == "k" * 40
