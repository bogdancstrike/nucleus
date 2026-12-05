"""The LLM client: request shape, streaming, tool calls, error classes, the fake: llm client limit."""

from __future__ import annotations

import time

import pytest

from src.config import Config
from src.core import llm
from tests.llm_client_support import _Resp, _client  # noqa: F401


def test_concurrency_limit_fails_fast_as_busy(monkeypatch):
    monkeypatch.setattr(Config, "LLM_MAX_CONCURRENCY", 1)
    monkeypatch.setattr(Config, "LLM_MAX_SECONDS", 0.1)
    client, _ = _client(_Resp(body={"choices": [{"message": {"content": "ok"}}]}),
                        _Resp(body={"choices": [{"message": {"content": "ok"}}]}))
    with llm.slot():
        t0 = time.monotonic()
        with pytest.raises(llm.LlmError) as e:
            client.chat([])
        assert e.value.code == "LLM_BUSY" and e.value.retryable
        assert time.monotonic() - t0 < 1
        with pytest.raises(llm.LlmError):
            list(client.stream([]))
    # The slot is released afterwards.
    assert client.chat([]).text == "ok"
    monkeypatch.setattr(Config, "LLM_MAX_CONCURRENCY", 4)
    llm._semaphore()


def test_unreadable_json_body_is_bad_output():
    client, _ = _client(_Resp(body=ValueError("not json")))
    with pytest.raises(llm.LlmError) as e:
        client.chat([])
    assert e.value.code == "LLM_BAD_OUTPUT"


def test_fake_header_only_when_allowed(app, monkeypatch):
    real = llm.GatewayClient("http://gw/v1", "k", "m")
    llm.set_client(real)
    try:
        with app.test_request_context(headers={llm.FAKE_HEADER: "fake"}):
            monkeypatch.setattr(Config, "LLM_ALLOW_FAKE_HEADER", False)
            assert llm.get_client() is real
            monkeypatch.setattr(Config, "LLM_ALLOW_FAKE_HEADER", True)
            assert isinstance(llm.get_client(), llm.FakeClient)
        with app.test_request_context():
            assert llm.get_client() is real
        assert llm.get_client() is real  # outside a request
    finally:
        llm.set_client(None)


def test_timeouts_become_a_clean_envelope():
    from src.services.ai import usage as ai

    err = ai.unavailable(llm.LlmError("LLM_TIMEOUT", "slow"))
    assert err.status_code == 503 and err.message == "The assistant took too long — try again."
    assert ai.unavailable(llm.LlmError("LLM_BUSY", "x")).status_code == 503
