"""Small pure-ish helpers whose failure modes the HTTP tests never reach: core units invalidates."""

from __future__ import annotations

import json
from datetime import timedelta
from types import SimpleNamespace

from tests.patching import patch_package
from tests.core_units_support import _Broken, _FakeRedis, _Socket, _resource, live  # noqa: F401


def test_a_working_cache_reads_through_bumps_and_invalidates(monkeypatch):
    from src.core.data import cache

    fake = _FakeRedis()
    patch_package(monkeypatch, cache, "client", lambda: fake)

    produced = []
    first = cache.aggregate("t", {"q": 1}, depends_on=("ticket",), producer=lambda: produced.append(1) or [1])
    again = cache.aggregate("t", {"q": 1}, depends_on=("ticket",), producer=lambda: produced.append(1) or [2])
    assert first == again == [1] and produced == [1]
    cache.bump("ticket")
    assert cache.generations("ticket") == {"ticket": 1}
    assert cache.aggregate("t", {"q": 1}, depends_on=("ticket",), producer=lambda: [3]) == [3]
    assert cache.incr("counter") == 1
    assert cache.invalidate("t") >= 1
    assert cache.health()["status"] == "healthy"


def test_a_message_reaches_every_open_tab_and_drops_closed_ones(live, monkeypatch):
    from src.core.data import cache

    patch_package(monkeypatch, cache, "client", lambda: None)
    open_tab, other_tab, closed_tab = _Socket(), _Socket(), _Socket(fails=True)
    for socket in (open_tab, other_tab, closed_tab):
        live.subscribe("u1", socket)
    assert live.connection_count("u1") == 3
    assert live.connection_count() == 3

    assert live.publish_to_user("u1", {"kind": "ping"}) == 2
    assert json.loads(open_tab.sent[0]) == {"kind": "ping"}
    assert live.connection_count("u1") == 2, "the closed socket was dropped"

    live.unsubscribe("u1", open_tab)
    live.unsubscribe("u1", other_tab)
    live.unsubscribe("u1", other_tab)  # twice is harmless
    live.unsubscribe("nobody", open_tab)
    assert live.connection_count() == 0
    assert live.health()["users"] == 0


def test_a_failed_fan_out_still_delivers_locally(live, monkeypatch):
    from src.core.data import cache

    patch_package(monkeypatch, cache, "client", lambda: _Broken())
    socket = _Socket()
    live.subscribe("u2", socket)
    assert live.publish_to_user("u2", {"n": 1}) == 1


def test_the_relay_needs_a_cache_and_starts_once(live, monkeypatch):
    from src.core.data import cache

    patch_package(monkeypatch, cache, "client", lambda: None)
    assert live.start_relay() is False

    socket = _Socket()
    live.subscribe("u3", socket)
    message = {"data": json.dumps({"user_id": "u3", "payload": {"hello": 1}})}

    class PubSub:
        def subscribe(self, _channel):
            pass

        def listen(self):
            yield message

    patch_package(monkeypatch, cache, "client", lambda: SimpleNamespace(pubsub=lambda **_: PubSub()))
    started = []

    class InlineThread:
        def __init__(self, target, **_kwargs):
            self.target = target

        def start(self):
            started.append(True)
            self.target()

    monkeypatch.setattr(live.threading, "Thread", InlineThread)
    assert live.start_relay() is True
    assert live.start_relay() is True
    assert started == [True], "a second call does not start a second relay"
    assert json.loads(socket.sent[0]) == {"hello": 1}


def test_an_empty_dataset_says_so_and_nothing_else():
    from src.services.records.catalog import _notes

    notes = _notes(_resource(), [], 0, None)
    assert [note["level"] for note in notes] == ["warning"]


def test_sparse_stale_and_unsearchable_datasets_are_described():
    from src.core.utils.clock import now
    from src.services.records.catalog import _notes

    fields = [{"label": f"F{i}", "completeness": 10.0} for i in range(7)]
    notes = _notes(_resource(searchable=False), fields, 100, now() - timedelta(days=400))
    messages = " ".join(note["message"] for note in notes)
    assert "and others" in messages
    assert "400 days" in messages or "399 days" in messages
    assert "free-text searchable" in messages
