"""Tool switches, the context meter, and the offline-media switch the SPA reads from `/meta/app`."""

from __future__ import annotations

import pytest

from src.config import Config
from src.services.ai import tools as assistant_tools
from src.services.ai.assistant import harness
from src.services.ai.tools.tool_names import TOOL_NAMES
from tests.assistant_support import BASE, _auth, _fake_model, _new, _principal, _script  # noqa: F401 - fixture

ME = f"{Config.API_PREFIX}/api/me"


def _tools_off(client, headers, names):
    return client.put(ME, json={"preferences": {"assistant": {"tools_off": names}}}, headers=headers)


@pytest.mark.database
def test_the_tool_names_are_exactly_the_tools_defined():
    defined = [t["function"]["name"] for t in [*assistant_tools.record_definitions(_principal()),
                                               assistant_tools.DOCUMENT_TOOL]]
    assert sorted(defined) == sorted(TOOL_NAMES)
    every = assistant_tools.definitions(_principal(), {"records": True, "collections": ["c"]}, off=["get_record"])
    assert "get_record" not in {t["function"]["name"] for t in every} and len(every) == len(TOOL_NAMES) - 1


@pytest.mark.database
def test_a_switched_off_tool_is_listed_off_and_left_out_of_the_turn(client, monkeypatch):
    h = _auth(monkeypatch)
    assert _tools_off(client, h, ["nope"]).status_code == 400
    assert _tools_off(client, h, ["global_search", "global_search"]).status_code == 200
    try:
        listed = client.get(f"{BASE}/tools", headers=h).get_json()
        assert [t["name"] for t in listed] == list(TOOL_NAMES)
        assert {t["name"]: t["enabled"] for t in listed}["global_search"] is False
        assert all(t["label"] and t["description"] for t in listed)

        convo = _new(client, h, mode="data")
        fake = _script("Nothing to look up.")
        client.post(f"{BASE}/conversations/{convo['id']}/messages", json={"content": "Hi"}, headers=h).get_data()
        sent = {t["function"]["name"] for t in fake.calls[0]["tools"]}
        assert "global_search" not in sent and "search_records" in sent
    finally:
        _tools_off(client, h, [])


def test_the_meter_counts_the_system_prompt_beside_the_messages():
    message = type("M", (), {"role": "user", "content": "x" * 400})()
    meter = harness.context_of([message], {"context_budget": 4000}, "s" * 800)
    assert meter == {"used": 300, "tokens": 300, "budget": 4000, "system": 200, "messages": 100,
                     "compacted": False}


@pytest.mark.database
def test_a_conversations_context_includes_its_system_prompt(client, monkeypatch):
    h = _auth(monkeypatch)
    convo = _new(client, h)
    meter = client.get(f"{BASE}/conversations/{convo['id']}/context", headers=h).get_json()
    assert meter["system"] > 0 and meter["messages"] == 0 and meter["used"] == meter["system"]
    assert set(meter) >= {"used", "budget", "system", "messages", "compacted"}
    detail = client.get(f"{BASE}/conversations/{convo['id']}", headers=h).get_json()
    assert detail["context"]["system"] == meter["system"]


@pytest.mark.database
def test_the_app_metadata_says_whether_answers_may_load_external_media(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.services.platform import settings
    from tests.personas import principal

    meta = f"{Config.API_PREFIX}/meta/app"
    assert client.get(meta).get_json()["features"]["external_media"] is True
    with session_scope() as session:
        settings.update_setting(session, "ai.external_media", {"value": False}, principal=principal(client.application))
    try:
        assert client.get(meta).get_json()["features"]["external_media"] is False
    finally:
        with session_scope() as session:
            settings.update_setting(session, "ai.external_media", {"value": True},
                                    principal=principal(client.application))


def test_without_a_database_the_media_switch_keeps_its_default(monkeypatch):
    from contextlib import contextmanager

    from sqlalchemy.exc import OperationalError

    from src.core.data import db
    from src.services.platform.settings.public_settings import public_settings

    @contextmanager
    def down():
        raise OperationalError("select 1", {}, Exception("connection refused"))
        yield

    monkeypatch.setattr(db, "session_scope", down)
    assert public_settings() == {"external_media": True}
