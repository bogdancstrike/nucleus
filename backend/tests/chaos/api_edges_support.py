"""Shared fixtures and helpers for the api edges tests."""

from __future__ import annotations

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


ROLES = {"admin": "administrator", "manager": "manager", "user": "user", "analyst": "analyst"}


@pytest.fixture()
def as_persona(monkeypatch):
    def _sign_in(name: str) -> dict[str, str]:
        claims = persona_claims(name, ROLES[name], sid=f"edge-{name}")
        monkeypatch.setattr("src.core.auth.tokens.verify_token", lambda _t: claims)
        return {"Authorization": f"Bearer edge-{name}"}

    return _sign_in


def _deep(levels: int) -> dict:
    node = {"type": "rule", "properties": {"field": "status", "operator": "equal", "value": ["OPEN"]}}
    for _ in range(levels):
        node = {"type": "group", "properties": {"conjunction": "AND"}, "children1": [node]}
    return node


def _rule(field: str, operator: str, value) -> dict:
    return {"type": "group", "children1": [
        {"type": "rule", "properties": {"field": field, "operator": operator, "value": value}}]}


def _ok_or_client_error(response, expected=(200, 400)):
    assert response.status_code in expected, (response.status_code, response.get_data(as_text=True)[:300])
    if response.status_code >= 400:
        body = response.get_json()
        assert body and body.get("error"), "a 4xx carries the error envelope"


@pytest.fixture()
def task(client, as_persona):
    headers = as_persona("admin")
    response = client.post(f"{PREFIX}/api/records/task", headers=headers, json={"title": "Edge concurrency task"})
    assert response.status_code == 201, response.get_data(as_text=True)[:300]
    return response.get_json()
