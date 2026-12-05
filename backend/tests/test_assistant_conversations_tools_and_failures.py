"""The AI assistant (§41–46): conversations, streamed turns, Data-mode tools,: assistant conversations tools and failures."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.config import Config
from src.core import llm
from tests.assistant_support import (  # noqa: F401
    BASE,
    _auth,
    _events,
    _fake_model,
    _new,
    _principal,
    _script,
)


@pytest.mark.database
def test_tool_rounds_are_bounded(client, monkeypatch):
    from src.services.ai import assistant as service

    h = _auth(monkeypatch)
    convo = _new(client, h, mode="data")
    loop = [llm.ChatResult(text="", tool_calls=[llm.ToolCall(f"c{i}", "global_search", {"text": "acme"})])
            for i in range(service.MAX_ROUNDS)]
    fake = _script(*loop, "Enough looking.")
    events = _events(client.post(f"{BASE}/conversations/{convo['id']}/messages",
                                 json={"content": "Search forever"}, headers=h))
    assert events[-1][1]["message"]["content"].endswith("Enough looking.")
    assert fake.calls[-1]["tools"] is None  # the last round may only answer


@pytest.mark.database
def test_a_model_failure_is_an_error_event_and_saved(client, monkeypatch):
    h = _auth(monkeypatch)
    convo = _new(client, h)

    def boom(messages, tools):
        raise llm.LlmError("LLM_TIMEOUT", "slow", retryable=True)

    _script(boom)
    events = _events(client.post(f"{BASE}/conversations/{convo['id']}/messages", json={"content": "hi"}, headers=h))
    assert events[-1][0] == "error" and events[-1][1]["message"] == "The assistant took too long — try again."
    assert events[-1][1]["message_saved"]["status"] == "error"


@pytest.mark.database
def test_stopping_saves_what_was_written(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.assistant import AssistantMessage
    from src.services.ai import assistant as service

    h = _auth(monkeypatch)
    convo = _new(client, h)
    principal = _principal()
    _script("one two three four five six seven eight nine ten eleven twelve")
    with session_scope() as session:
        turn = service.begin_turn(session, convo["id"], {"content": "count"}, principal=principal)
    stream = service.stream_turn(turn, principal=principal)
    next(stream)  # start
    next(stream)  # the first words
    stream.close()  # the reader pressed Stop
    with session_scope() as session:
        saved = session.scalars(select(AssistantMessage).where(
            AssistantMessage.conversation_id == turn["conversation_id"], AssistantMessage.role == "assistant")).one()
        assert saved.status == "stopped" and saved.content == "one two three fo"


@pytest.mark.database
def test_rate_limit_and_permission(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.core.http.errors import ForbiddenError, RateLimitedError
    from src.services.ai import assistant as service
    from src.services.ai import usage as ai

    from datetime import timedelta

    from sqlalchemy import func, select

    from src.core.utils.clock import now
    from src.models.assistant import AiUsage

    h = _auth(monkeypatch)
    convo = _new(client, h)
    # The admin persona is shared with whoever else uses the stack (and with
    # the tests before this one): count the calls already made this minute so
    # the limit leaves room for exactly one more.
    with session_scope() as session:
        admin_id = _principal().user_id
        recent = session.scalar(
            select(func.count()).select_from(AiUsage).where(
                AiUsage.user_id == admin_id, AiUsage.created_at > now() - timedelta(minutes=1)
            )
        ) or 0
    monkeypatch.setattr(Config, "LLM_RATE_PER_MINUTE", recent + 1)
    _events(client.post(f"{BASE}/conversations/{convo['id']}/messages", json={"content": "one"}, headers=h))
    refused = client.post(f"{BASE}/conversations/{convo['id']}/messages", json={"content": "two"}, headers=h)
    assert refused.status_code == 429 and refused.get_json()["error"] == "rate_limited"

    nobody = _principal(permissions=("records.view",))
    with session_scope() as session:
        with pytest.raises(ForbiddenError):
            service.list_conversations(session, {}, principal=nobody)
        with pytest.raises(ForbiddenError):
            ai.guard(session, nobody, "chat")
        monkeypatch.setattr(Config, "LLM_RATE_PER_MINUTE", 1000)
        ai.guard(session, _principal(), "chat")
        with pytest.raises(RateLimitedError):
            monkeypatch.setattr(Config, "LLM_RATE_PER_MINUTE", 1)
            ai.guard(session, _principal(), "chat")
