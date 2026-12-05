"""Presence (§47) and the live channel's broadcast — presence."""

from __future__ import annotations

import json
import time

import pytest

from tests.patching import patch_package
from src.core.data import cache
from src.services.collaboration import live, presence
from src.services.collaboration import redis_relay
from tests.presence_support import BrokenRedis, FakeRedis, broadcasts, store  # noqa: F401


def test_a_socket_makes_its_owner_online_and_the_last_one_offline(store, broadcasts):
    assert presence.connected("u1") == "online"
    assert presence.connected("u1") == "online"  # a second tab
    assert broadcasts == [{"type": "presence", "user_id": "u1", "status": "online"}]
    assert presence.status_of(["u1", "u2", ""]) == {"u1": "online", "u2": "offline"}
    assert presence.status_of([]) == {}

    assert presence.disconnected("u1") == "online", "one tab is still open"
    assert presence.disconnected("u1") == "offline"
    assert broadcasts[-1] == {"type": "presence", "user_id": "u1", "status": "offline"}
    assert presence.status_of(["u1"]) == {"u1": "offline"}


def test_the_browser_reports_away_and_back(store, broadcasts):
    presence.connected("u1")
    assert presence.set_status("u1", "AWAY") == {"user_id": "u1", "status": "away"}
    assert presence.everyone() == {"u1": "away"}
    presence.set_status("u1", "away")  # unchanged: no second broadcast
    assert [item["status"] for item in broadcasts] == ["online", "away"]
    # A heartbeat keeps the status it has rather than resetting it.
    presence.heartbeat("u1")
    assert presence.status_of(["u1"]) == {"u1": "away"}
    # A new tab does not make an away person online.
    assert presence.connected("u1") == "away"

    with pytest.raises(Exception):
        presence.set_status("u1", "invisible")


def test_a_heartbeat_revives_a_status_that_lapsed(store, broadcasts):
    presence.heartbeat("u9")
    assert presence.status_of(["u9"]) == {"u9": "online"}


def test_only_the_heartbeat_and_a_status_are_accepted_from_the_socket(store, broadcasts):
    assert presence.client_frame("u1", "pong") is True
    assert presence.client_frame("u1", json.dumps({"type": "presence", "status": "away"})) is True
    assert presence.status_of(["u1"]) == {"u1": "away"}
    assert presence.client_frame("u1", json.dumps({"type": "presence", "status": "bogus"})) is False
    assert presence.client_frame("u1", json.dumps({"type": "delete_everything"})) is False
    assert presence.client_frame("u1", "{not json") is False
    assert presence.client_frame("u1", "hello") is False
    assert presence.client_frame("u1", "[1]") is False


def test_a_lapsed_local_status_reads_as_offline(monkeypatch, broadcasts):
    patch_package(monkeypatch, cache, "client", lambda: None)
    presence.set_status("u1", "online")
    monkeypatch.setattr(time, "monotonic", lambda: 10**12)
    assert presence.status_of(["u1"]) == {"u1": "offline"}
    assert presence.everyone() == {}


def test_a_broadcast_reaches_every_socket_and_skips_its_own_echo(monkeypatch):
    class Socket:
        def __init__(self):
            self.sent = []

        def send(self, message):
            self.sent.append(json.loads(message))

    fake = FakeRedis()
    patch_package(monkeypatch, cache, "client", lambda: fake)
    first, second = Socket(), Socket()
    live.subscribe("a", first)
    live.subscribe("b", second)
    try:
        assert set(live.connected_user_ids()) >= {"a", "b"}
        assert live.publish_to_all({"type": "presence"}) >= 2
        assert first.sent == [{"type": "presence"}] and second.sent == [{"type": "presence"}]
        channel, message = fake.published[-1]
        body = json.loads(message)
        assert body["user_id"] == live.EVERYONE and body["origin"] == live.ORIGIN

        # The copy of our own publish that comes back is not delivered twice…
        assert redis_relay.relay(body) == 0
        # …but one from another worker is, to everybody or to one person.
        assert redis_relay.relay({**body, "origin": "elsewhere"}) >= 2
        assert redis_relay.relay({"user_id": "a", "payload": {"type": "x"}, "origin": "elsewhere"}) == 1
        assert first.sent[-1] == {"type": "x"}
    finally:
        live.unsubscribe("a", first)
        live.unsubscribe("b", second)


def test_a_broadcast_survives_a_cache_that_refuses(monkeypatch):
    patch_package(monkeypatch, cache, "client", lambda: BrokenRedis())
    assert live.publish_to_all({"type": "presence"}) >= 0
