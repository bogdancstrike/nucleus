"""The LLM client: request shape, streaming, tool calls, error classes, the fake: llm client stream."""

from __future__ import annotations

import time

import pytest
import requests

from src.config import Config
from src.core import llm
from tests.llm_client_support import _Resp, _client, _sse  # noqa: F401


def test_parse_json_variants():
    assert llm.parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert llm.parse_json('Here: {"b": 2}') == {"b": 2}
    assert llm.parse_json("[1]") == [1]
    assert llm.ChatResult(text='{"c":3}').json() == {"c": 3}
    with pytest.raises(llm.LlmError):
        llm.parse_json("no json here")


def test_usage_helpers():
    u = llm.usage_from({"prompt_tokens": "x", "completion_tokens": 3})
    assert u.prompt_tokens == 0 and u.completion_tokens == 3
    assert u.add(llm.Usage(1, 1, 1, 1, 1)).to_dict()["total_tokens"] == 5
    assert llm.usage_from(None).total_tokens == 0


def test_fake_rule_calls_first_tool_then_summarises():
    fake = llm.FakeClient()
    tools = [{"type": "function", "function": {"name": "search_records", "parameters": {
        "type": "object", "required": ["entity"],
        "properties": {"query": {"type": "string"}, "limit": {"type": "integer"},
                       "entity": {"type": "string", "enum": ["tasks", "projects"]}}}}}]
    msgs = [{"role": "user", "content": "Which overdue tasks belong to Alice?"}]
    first = fake.chat(msgs, tools)
    assert first.finish_reason == "tool_calls"
    call = first.tool_calls[0]
    assert call.name == "search_records" and call.arguments == {"query": "Which overdue tasks", "limit": 5, "entity": "tasks"}
    msgs += [first.assistant_message(), {"role": "tool", "tool_call_id": call.id, "content": '{"rows": 2}'}]
    second = fake.chat(msgs, tools)
    assert not second.tool_calls and '{"rows": 2}' in second.text
    assert fake.chat([{"role": "user", "content": [{"type": "text", "text": "hey"}]}]).text.startswith("**(fake model)**")
    assert fake.chat([{"role": "user", "content": "x"}], json_mode=True).text == "{}"
    assert len(fake.calls) == 4


def test_fake_script_and_stream():
    fake = llm.FakeClient(script=["scripted text " * 3, lambda m, t: "from callable",
                                  llm.ChatResult(text="", tool_calls=[llm.ToolCall("c", "t", {})])])
    events = list(fake.stream([{"role": "user", "content": "q"}]))
    assert "".join(e.delta for e in events if e.kind == "text") == "scripted text " * 3
    assert events[-1].kind == "done" and events[-1].result.usage.prompt_tokens >= 1
    assert fake.chat([]).text == "from callable"
    events = list(fake.stream([]))
    assert [e.kind for e in events] == ["tool_call", "done"]
    assert len(fake.embed(["alpha beta", "alpha beta"])[0]) == 256
    assert fake.embed(["same"]) == fake.embed(["same"])


def test_selection(monkeypatch):
    llm.set_client(None)
    monkeypatch.setattr(Config, "LLM_MODE", "auto")
    monkeypatch.setattr(Config, "LLM_API_KEY", "")
    assert llm.mode() == "fake"
    assert isinstance(llm.get_client(), llm.FakeClient) and not llm.is_real()
    llm.set_client(None)
    monkeypatch.setattr(Config, "LLM_API_KEY", "k")
    assert llm.mode() == "real"
    assert isinstance(llm.get_client(), llm.GatewayClient) and llm.is_real()
    monkeypatch.setattr(Config, "LLM_MODE", "fake")
    assert llm.mode() == "fake"
    llm.set_client(None)


def test_max_seconds_defaults_to_three_in_test_profile():
    # conftest sets ENVIRONMENT=test before src.config is imported.
    assert Config.LLM_MAX_SECONDS == 3
    assert llm.max_seconds() == 3


def test_requests_are_capped_by_max_seconds(monkeypatch):
    monkeypatch.setattr(Config, "LLM_MAX_SECONDS", 1.5)
    client, session = _client(_Resp(body={"choices": [{"message": {"content": "ok"}}]}))
    client.timeout = 90
    assert client.chat([]).text == "ok"
    # The read timeout handed to requests never exceeds the cap.
    assert session.sent and client._cap() == 1.5


def test_stream_total_duration_is_capped(monkeypatch):
    monkeypatch.setattr(Config, "LLM_MAX_SECONDS", 2)
    clock = {"t": 100.0}

    def tick():
        clock["t"] += 0.9  # each read "takes" 0.9s
        return clock["t"]

    monkeypatch.setattr(time, "monotonic", tick)
    lines = [_sse({"choices": [{"delta": {"content": "x"}}]})] * 50
    client, _ = _client(_Resp(lines=lines))
    with pytest.raises(llm.LlmError) as e:
        list(client.stream([]))
    assert e.value.code == "LLM_TIMEOUT" and e.value.retryable


def test_stream_read_timeout_is_a_timeout():
    client, _ = _client(_Resp(lines=[requests.Timeout()]))
    with pytest.raises(llm.LlmError) as e:
        list(client.stream([]))
    assert e.value.code == "LLM_TIMEOUT"


def test_expired_deadline_refuses_before_sending():
    with pytest.raises(llm.LlmError) as e:
        llm._bounded(0, lambda: None)
    assert e.value.code == "LLM_TIMEOUT"
    assert llm._bounded(1, lambda x: x * 2, 4) == 8
