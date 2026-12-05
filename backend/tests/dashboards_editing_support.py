"""Shared fixtures and helpers for the dashboards editing tests."""

from __future__ import annotations

from uuid import uuid4

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


DASHBOARDS = f"{PREFIX}/api/dashboards"


MISSING = "00000000-0000-0000-0000-000000000000"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"dash-edit-{username}"),
    )
    return {"Authorization": f"Bearer dash-edit-{username}"}


def _create(client, headers, **payload):
    payload.setdefault("name", f"Editing {uuid4().hex[:8]}")
    response = client.post(DASHBOARDS, json=payload, headers=headers)
    assert response.status_code == 201, response.get_data(as_text=True)
    return response.get_json()
