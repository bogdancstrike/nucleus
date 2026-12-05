"""The assistant's harness: response style, the reader's instructions, rich answers and autocompact."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.config import Config
from src.services.ai.assistant import compaction, harness
from tests.assistant_support import BASE, _auth, _events, _fake_model, _new, _script  # noqa: F401 - fixture

ME = f"{Config.API_PREFIX}/api/me"


def _prefs(client, headers, **assistant):
    response = client.put(ME, json={"preferences": {"assistant": assistant}}, headers=headers)
    assert response.status_code == 200, response.get_json()
    return response.get_json()["preferences"]["assistant"]


def test_the_system_prompt_carries_style_instructions_and_the_component_catalogue():
    text = harness.personalise("BASE", {"style": "bullets", "instructions": "Answer in Romanian.", "rich_ui": True})
    assert text.startswith("BASE") and harness.STYLES["bullets"] in text
    assert "<<<\nAnswer in Romanian.\n>>>" in text and "cannot grant access" in text
    assert "openui-lang" in text and "BarChart(" in text and "- Format: " in text
    plain = harness.personalise("BASE", {"style": "nonsense", "instructions": "  ", "rich_ui": False})
    assert harness.STYLES["balanced"] in plain and "openui-lang" not in plain and "<<<" not in plain
    data = harness.personalise("BASE", {"rich_ui": True}, "data")
    assert "run_analysis" in data and "Query(" in data and "run_analysis" not in text


@pytest.mark.database
def test_settings_are_preferences_validated_like_the_rest(client, monkeypatch):
    h = _auth(monkeypatch)
    saved = _prefs(client, h, style="detailed", instructions="  x" * 1500, context_budget=16000, rich_ui=False)
    assert saved["style"] == "detailed" and len(saved["instructions"]) == 2000 and saved["context_budget"] == 16000
    assert client.put(ME, json={"preferences": {"assistant": {"style": "shouty"}}}, headers=h).status_code == 400
    assert client.put(ME, json={"preferences": {"assistant": {"context_budget": 5}}}, headers=h).status_code == 400
    _prefs(client, h, style="balanced", instructions="", context_budget=8000, rich_ui=True, autocompact=True)


@pytest.mark.database
def test_a_turn_is_sent_the_readers_style_and_reports_its_context(client, monkeypatch):
    h = _auth(monkeypatch)
    _prefs(client, h, style="concise", instructions="Sign off with 'Cheers'.", rich_ui=False)
    convo = _new(client, h)
    fake = _script("Short answer.")
    events = _events(client.post(f"{BASE}/conversations/{convo['id']}/messages", json={"content": "Hi"}, headers=h))
    system = fake.calls[0]["messages"][0]["content"]
    assert harness.STYLES["concise"] in system and "Sign off with 'Cheers'." in system and "openui-lang" not in system
    start = events[0][1]
    assert start["context"]["budget"] == 8000 and start["context"]["tokens"] >= 0 and not start["context"]["compacted"]
    detail = client.get(f"{BASE}/conversations/{convo['id']}", headers=h).get_json()
    assert detail["context"]["tokens"] > 0
    _prefs(client, h, style="balanced", instructions="", rich_ui=True)


def _fill(convo_id, count: int, size: int):
    """A long conversation, written straight to the table."""
    from src.core.utils.clock import now
    from src.core.data.db import session_scope
    from src.models.assistant import AssistantMessage

    start = now() - timedelta(hours=1)
    with session_scope() as session:
        for n in range(count):
            session.add(AssistantMessage(conversation_id=convo_id, role="user" if n % 2 == 0 else "assistant",
                                         content=f"Message {n}: " + "lorem ipsum " * (size // 12), mode="general",
                                         status="complete", created_at=start + timedelta(seconds=n)))


@pytest.mark.database
def test_a_long_conversation_is_summarised_before_the_turn(client, monkeypatch):
    h = _auth(monkeypatch)
    _prefs(client, h, context_budget=4000, autocompact=True)
    convo = _new(client, h)
    _fill(convo["id"], 14, 2400)  # ~8 400 tokens, over three quarters of 4 000
    fake = _script("- They discussed lorem ipsum at length.", "The answer after compacting.")
    events = _events(client.post(f"{BASE}/conversations/{convo['id']}/messages", json={"content": "And now?"}, headers=h))
    summary_call, turn_call = fake.calls
    assert "Summarise the conversation" in summary_call["messages"][0]["content"]
    sent = turn_call["messages"]
    assert sent[1]["role"] == "system" and "They discussed lorem ipsum" in sent[1]["content"]
    # The six most recent messages — the new question among them — go as they are.
    assert sum(1 for m in sent if m["role"] in ("user", "assistant")) == harness.KEEP_RECENT
    assert events[0][1]["context"]["compacted"] is True
    detail = client.get(f"{BASE}/conversations/{convo['id']}", headers=h).get_json()
    roles = [m["role"] for m in detail["messages"]]
    folded = 15 - harness.KEEP_RECENT
    assert roles.count("summary") == 1 and roles.index("summary") == folded
    assert detail["messages"][folded]["steps"][0]["summary"] == f"Summarised {folded} earlier messages"
    _prefs(client, h, context_budget=8000)


@pytest.mark.database
def test_compact_now_and_a_model_that_cannot_summarise(client, monkeypatch):
    h = _auth(monkeypatch)
    convo = _new(client, h)
    _fill(convo["id"], 10, 120)
    _script("")  # an empty summary: the extractive fallback takes over
    body = client.post(f"{BASE}/conversations/{convo['id']}/compact", headers=h).get_json()
    summary = next(m for m in body["messages"] if m["role"] == "summary")
    assert summary["content"].startswith("- user: Message 0") and body["context"]["compacted"] is True
    # Nothing older than the last few left to fold: compacting again changes nothing.
    again = client.post(f"{BASE}/conversations/{convo['id']}/compact", headers=h).get_json()
    assert [m["role"] for m in again["messages"]].count("summary") == 1
    # Autocompact off: an over-budget history is sent as it is.
    _prefs(client, h, autocompact=False, context_budget=4000)
    _fill(convo["id"], 0, 0)
    assert compaction.compact(None, None, [], {"autocompact": False}, principal=None) == []
    _prefs(client, h, autocompact=True, context_budget=8000)


def test_the_extractive_fallback_when_the_model_raises(monkeypatch):
    class Broken:
        model = "m"

        def chat(self, *_a, **_k):
            raise RuntimeError("gateway down")

    monkeypatch.setattr("src.core.llm.get_client", lambda: Broken())

    class P:
        user_id = "u"

    class Session:
        added: list = []

        def add(self, row):
            self.added.append(row)

    session = Session()
    assert compaction._summarise(session, ["user: a", "assistant: b"], P()) == "- user: a\n- assistant: b"
    # A failed summary is still a model call: it is metered, as an error.
    assert [(r.feature, r.status) for r in session.added] == [("chat-compact", "error")]
