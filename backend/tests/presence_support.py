"""Shared fixtures and helpers for the presence tests."""

from __future__ import annotations

import pytest

from tests.patching import patch_package
from src.core.data import cache
from src.services.collaboration import live, presence


class FakeRedis:
    def __init__(self):
        self.values: dict[str, str] = {}
        self.published: list[tuple[str, str]] = []

    def get(self, key):
        return self.values.get(key)

    def set(self, key, value, ex=None):
        self.values[key] = value

    def delete(self, *keys):
        for key in keys:
            self.values.pop(key, None)

    def incrby(self, key, amount):
        self.values[key] = str(int(self.values.get(key, "0")) + amount)
        return int(self.values[key])

    def expire(self, key, seconds):
        return True

    def mget(self, keys):
        return [self.values.get(key) for key in keys]

    def scan_iter(self, match, count=None):
        prefix = match.rstrip("*")
        return [key for key in list(self.values) if key.startswith(prefix)]

    def publish(self, channel, message):
        self.published.append((channel, message))


class BrokenRedis:
    def __getattr__(self, name):
        def fail(*args, **kwargs):
            raise ConnectionError("down")

        return fail


@pytest.fixture()
def broadcasts(monkeypatch):
    sent: list[dict] = []
    monkeypatch.setattr(live, "publish_to_all", lambda payload: sent.append(payload) or 0)
    presence.reset_for_tests()
    yield sent
    presence.reset_for_tests()


@pytest.fixture(params=["local", "redis", "broken"])
def store(request, monkeypatch):
    client = {"local": None, "redis": FakeRedis(), "broken": BrokenRedis()}[request.param]
    patch_package(monkeypatch, cache, "client", lambda: client)
    return client
