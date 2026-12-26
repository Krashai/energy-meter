"""Passwords could be guessed without any limit."""

import asyncio

import pytest

from src.web import login_limiter


@pytest.fixture(autouse=True)
def clean_limiter():
    login_limiter._failures.clear()
    yield
    login_limiter._failures.clear()


async def login(client, password="wrong", username="admin", address="10.1.1.1"):
    return await client.post("/auth/login", data={"username": username, "password": password},
                             headers={"X-Real-IP": address})


async def test_guessing_is_blocked_for_that_address_only(api_client):
    # sent at once, so that parallel guesses are counted too
    codes = [r.status_code for r in await asyncio.gather(*(login(api_client) for _ in range(14)))]
    assert sorted(codes) == [401] * 10 + [429] * 4
    blocked = await login(api_client, "admin123")
    assert blocked.status_code == 429 and 0 < int(blocked.headers["Retry-After"]) <= 900
    assert (await login(api_client, "admin123", address="10.1.1.2")).status_code == 200


async def test_block_ends_after_the_window(api_client, monkeypatch):
    for _ in range(10):
        login_limiter.record_failure("10.1.1.1", "admin")
    now = login_limiter.time.monotonic()
    monkeypatch.setattr(login_limiter, "time", type("T", (), {"monotonic": lambda: now + 901}))
    assert login_limiter.seconds_to_wait("10.1.1.1", "admin") == 0
    assert (await login(api_client, "admin123")).status_code == 200


async def test_a_good_login_forgets_earlier_mistakes(api_client):
    for _ in range(3):
        for _ in range(9):
            login_limiter.record_failure("10.1.1.1", "admin")
        assert (await login(api_client, "admin123")).status_code == 200


async def test_good_logins_are_not_counted(api_client):
    for n in range(60):  # e.g. many people behind one address
        login_limiter.record_failure("10.1.1.1", f"user{n}")
        login_limiter.record_success("10.1.1.1", f"user{n}")
    assert login_limiter.seconds_to_wait("10.1.1.1", "admin") == 0


def test_trying_many_names_is_blocked_and_memory_is_bounded(monkeypatch):
    for n in range(50):
        login_limiter.record_failure("10.1.1.1", f"user{n}")
    assert login_limiter.seconds_to_wait("10.1.1.1", "someone") > 0
    monkeypatch.setattr(login_limiter, "MAX_KEYS", 100)
    for n in range(1000):
        login_limiter.record_failure(f"10.2.{n // 250}.{n % 250}", "x")
    assert len(login_limiter._failures) <= 102
