"""Shared fixtures and helpers for the core units tests."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from tests.patching import patch_package


class _Broken:
    """A Redis client every call of which fails, as a dropped connection does."""

    def __getattr__(self, _name):
        def fail(*_args, **_kwargs):
            raise ConnectionError("redis went away")

        return fail


@pytest.fixture()
def broken_cache(monkeypatch):
    from src.core.data import cache

    patch_package(monkeypatch, cache, "client", lambda: _Broken())
    return cache


class _FakeRedis:
    def __init__(self):
        self.store: dict[str, str] = {}

    def get(self, key):
        return self.store.get(key)

    def set(self, key, value, ex=None):
        self.store[key] = value

    def mget(self, keys):
        return [self.store.get(key) for key in keys]

    def scan_iter(self, match, count):
        prefix = match.rstrip("*")
        return [key for key in list(self.store) if key.startswith(prefix)]

    def delete(self, key):
        self.store.pop(key, None)

    def ping(self):
        return True

    def pipeline(self):
        outer = self

        class Pipe:
            def __init__(self):
                self.ops = []

            def incr(self, key):
                self.ops.append(("incr", key))

            def expire(self, key, ttl):
                self.ops.append(("expire", key))

            def execute(self):
                results = []
                for op, key in self.ops:
                    if op == "incr":
                        outer.store[key] = str(int(outer.store.get(key) or 0) + 1)
                        results.append(int(outer.store[key]))
                    else:
                        results.append(True)
                return results

        return Pipe()


class _Socket:
    def __init__(self, fails: bool = False):
        self.sent: list[str] = []
        self.fails = fails

    def send(self, message):
        if self.fails:
            raise OSError("closed")
        self.sent.append(message)


@pytest.fixture()
def live(monkeypatch):
    """The live channel with the relay's entry points beside it, both reset."""
    from src.services.collaboration import live as module
    from src.services.collaboration import redis_relay

    monkeypatch.setattr(module, "_subscribers", type(module._subscribers)(set))
    monkeypatch.setattr(redis_relay, "_relay_started", False)
    for name in ("health", "start_relay"):
        monkeypatch.setattr(module, name, getattr(redis_relay, name), raising=False)
    return module


def _resource(searchable=True):
    return SimpleNamespace(fields=SimpleNamespace(searchable=["name"] if searchable else []))
