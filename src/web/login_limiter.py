"""Slows down password guessing: a sliding window of failed logins, kept in memory."""

import math
import time
from collections import deque

WINDOW_SECONDS = 15 * 60
MAX_PER_USER = 10  # failures of one address for one user name
MAX_PER_ADDRESS = 50  # failures of one address for any user name
MAX_KEYS = 10_000

_failures: dict[tuple[str, ...], deque[float]] = {}


def _recent(key: tuple[str, ...], now: float) -> deque[float]:
    times = _failures.get(key, deque())
    while times and times[0] <= now - WINDOW_SECONDS:
        times.popleft()
    if not times:
        _failures.pop(key, None)
    return times


def _keys(address: str, username: str) -> tuple[tuple[tuple[str, ...], int], ...]:
    return ((address, username), MAX_PER_USER), ((address,), MAX_PER_ADDRESS)


def seconds_to_wait(address: str, username: str) -> int:
    """0 when a login may be tried, otherwise how long the caller has to wait."""
    now = time.monotonic()
    wait = 0.0
    for key, limit in _keys(address, username):
        times = _recent(key, now)
        if len(times) >= limit:
            wait = max(wait, times[-limit] + WINDOW_SECONDS - now)
    return math.ceil(wait)


def record_failure(address: str, username: str) -> None:
    now = time.monotonic()
    if len(_failures) >= MAX_KEYS:
        for key in list(_failures):
            _recent(key, now)
        if len(_failures) >= MAX_KEYS:
            _failures.clear()
    for key, _ in _keys(address, username):
        _failures.setdefault(key, deque()).append(now)


def record_success(address: str, username: str) -> None:
    _failures.pop((address, username), None)
    if times := _failures.get((address,)):
        times.pop()  # this attempt was counted before the password was checked
