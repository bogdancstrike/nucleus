"""Shared fixtures and helpers for the developer portal tests."""

from __future__ import annotations

import uuid

from tests.conftest import persona_claims
from src.config import Config


PREFIX = Config.API_PREFIX


CLIENTS = f"{PREFIX}/admin/api-clients"


DEV = f"{PREFIX}/api/developers"


def _auth(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _token: persona_claims(username, role, sid=f"dev-{username}"))
    return {"Authorization": f"Bearer dev-{username}"}


def _client(client, headers, **extra) -> dict:
    body = {"name": f"Portal test {uuid.uuid4().hex[:6]}", "scopes": ["records.view"], **extra}
    answer = client.post(CLIENTS, headers=headers, json=body)
    assert answer.status_code == 201, answer.get_json()
    return answer.get_json()
