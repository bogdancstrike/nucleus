"""Shared fixtures and helpers for the redis chaos tests."""

from __future__ import annotations

import pytest

from src.config import Config
from src.core.data import cache
from tests.patching import patch_package


@pytest.fixture()
def fresh_cache(monkeypatch):
    """A cache module in its pristine state, with caching switched on."""
    monkeypatch.setattr(Config, "CACHE_ENABLED", True)
    patch_package(monkeypatch, cache, "_client", None)
    patch_package(monkeypatch, cache, "_unavailable", False)
    patch_package(monkeypatch, cache, "_retry_at", 0.0)
    patch_package(monkeypatch, cache, "_lost_bumps", set())
    clock = {"now": 1000.0}
    monkeypatch.setattr("time.monotonic", lambda: clock["now"])
    return clock


class _HungRedis:
    """Connected, then every command times out — Redis wedged mid-flight."""

    def __init__(self):
        self.calls = 0

    def ping(self):
        return True

    def _hang(self, *_args, **_kwargs):
        from redis.exceptions import TimeoutError as RedisTimeoutError

        self.calls += 1
        raise RedisTimeoutError("Timeout reading from socket")

    get = set = mget = incr = _hang

    def pipeline(self):
        return self

    def execute(self):
        return self._hang()

    def expire(self, *_args):
        return self


class _GoodRedis:
    def __init__(self, store=None):
        self.store = {} if store is None else store
        self.pinged = 0

    def ping(self):
        self.pinged += 1
        return True

    def get(self, key):
        return self.store.get(key)

    def set(self, key, value, ex=None):
        self.store[key] = value

    def mget(self, keys):
        return [self.store.get(k) for k in keys]

    def incr(self, key):
        self.store[key] = str(int(self.store.get(key) or 0) + 1)
        return int(self.store[key])

    def scan_iter(self, match="*", count=None):
        import fnmatch

        return [k for k in list(self.store) if fnmatch.fnmatch(k, match)]
