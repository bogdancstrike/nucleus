"""Shared fixtures and helpers for the insights tests."""

from __future__ import annotations

import pytest

from tests.conftest import persona_claims
from src.config import Config
from src.core import llm


PREFIX = Config.API_PREFIX


API = f"{PREFIX}/api/insights"


def _as(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _token: persona_claims(username, role, sid=f"in-{username}"))
    return {"Authorization": f"Bearer in-{username}"}


@pytest.fixture()
def fake_ai():
    llm.set_client(llm.FakeClient())
    yield
    llm.set_client(None)


SPEC = {
    "title": "Orders by channel",
    "summary": "Where orders come from.",
    "blocks": [
        {"type": "kpi", "label": "Orders", "query": {"dataset": "order", "measures": ["count"]}},
        {"type": "bar", "title": "By channel", "query": {"dataset": "order", "dimensions": ["channel"]}},
        {"type": "hologram", "title": "Unknown"},
        {"type": "markdown", "text": "**Phone** leads."},
    ],
}
