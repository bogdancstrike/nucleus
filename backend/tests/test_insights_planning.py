"""Insights (§43): a question, a page composed from the registry, data bound as the viewer: insights planning."""

from __future__ import annotations

import json

import pytest

from src.core import llm
from tests.insights_support import API, SPEC, _as, fake_ai  # noqa: F401


@pytest.mark.database
def test_without_a_model_the_planner_composes_a_page_for_the_dataset_named(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    draft = client.post(f"{API}/generate", json={"question": "How are support tickets doing?"}, headers=headers)
    assert draft.status_code == 200, draft.get_json()
    body = draft.get_json()
    assert body["source"] == "fallback" and body["id"] is None
    assert body["title"] == "Support at a glance"
    kinds = [node["type"] for node in body["rendered"]["blocks"]]
    assert "kpi" in kinds and "line" in kinds
    first = body["rendered"]["blocks"][0]
    assert isinstance(first["data"]["value"], (int, float))


@pytest.mark.database
def test_the_model_looks_with_tools_then_answers_with_a_spec(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    look = llm.ChatResult(text="", tool_calls=[
        llm.ToolCall("c1", "run_analysis", {"dataset": "order", "dimensions": ["channel"]}),
        llm.ToolCall("c2", "list_records", {"dataset": "order", "limit": 3}),
        llm.ToolCall("c3", "run_analysis", {"dataset": "nope"}),
        llm.ToolCall("c4", "draw_unicorn", {}),
    ])
    script = llm.FakeClient(script=[look, json.dumps(SPEC)])
    llm.set_client(script)
    body = client.post(f"{API}/generate", json={"question": "Where do orders come from?"}, headers=headers).get_json()
    assert body["source"] == "ai"
    assert [n["type"] for n in body["rendered"]["blocks"]] == ["kpi", "bar", "markdown"]
    assert any("hologram" in w for w in body["warnings"])
    bar = body["rendered"]["blocks"][1]["data"]
    assert len(bar["categories"]) == len(bar["series"][0]["values"]) > 0
    # The tool results went back to the model, errors included.
    tool_messages = [m for m in script.calls[1]["messages"] if m["role"] == "tool"]
    assert len(tool_messages) == 4
    assert "error" in tool_messages[2]["content"] and "unknown tool" in tool_messages[3]["content"]


@pytest.mark.database
def test_an_unusable_model_answer_falls_back_to_the_planner(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    llm.set_client(llm.FakeClient(script=['{"title": "x", "blocks": [{"type": "nonsense"}]}']))
    body = client.post(f"{API}/generate", json={"question": "device battery"}, headers=headers).get_json()
    assert body["source"] == "fallback" and body["title"] == "Fleet health"
    assert any("could not be used" in w for w in body["warnings"])

    class Down(llm.FakeClient):
        def chat(self, *args, **kwargs):
            raise llm.LlmError("LLM_TIMEOUT", "slow", retryable=True)

    llm.set_client(Down(script=["x"]))
    body = client.post(f"{API}/generate", json={"question": "project budget"}, headers=headers).get_json()
    assert body["source"] == "fallback" and any("not available" in w for w in body["warnings"])

    class Busy(Down):
        def chat(self, *args, **kwargs):
            raise llm.LlmError("LLM_BUSY", "busy", retryable=True)

    llm.set_client(Busy(script=["x"]))
    assert client.post(f"{API}/generate", json={"question": "orders"}, headers=headers).status_code == 503


@pytest.mark.database
def test_a_model_that_keeps_calling_tools_is_asked_for_the_page(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    look = llm.ChatResult(text="", tool_calls=[llm.ToolCall("c", "run_analysis", {"dataset": "order"})])
    script = llm.FakeClient(script=[look, look, look, "```json\n" + json.dumps(SPEC) + "\n```"])
    llm.set_client(script)
    body = client.post(f"{API}/generate", json={"question": "orders"}, headers=headers).get_json()
    assert body["source"] == "ai" and len(script.calls) == 4
    assert script.calls[-1]["json_mode"] is True
