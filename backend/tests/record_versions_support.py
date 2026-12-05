"""Shared fixtures and helpers for the record versions tests."""

from __future__ import annotations

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


TASKS = f"{PREFIX}/api/records/task"


def _auth(monkeypatch, username: str = "admin", role: str = "administrator") -> dict[str, str]:
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _t: persona_claims(username, role, sid=f"versions-{username}"))
    return {"Authorization": f"Bearer versions-{username}"}


@pytest.fixture()
def headers(monkeypatch):
    return _auth(monkeypatch)


@pytest.fixture()
def task(client, headers):
    """A task with three versions: created, re-prioritised, renamed and progressed."""
    made = client.post(TASKS, json={"title": "Version probe", "priority": "LOW", "progress": 10}, headers=headers)
    assert made.status_code == 201, made.get_json()
    ident = made.get_json()["id"]
    assert client.put(f"{TASKS}/{ident}", json={"priority": "HIGH"}, headers=headers).status_code == 200
    assert client.put(f"{TASKS}/{ident}", json={"title": "Version probe, renamed", "progress": 60},
                      headers=headers).status_code == 200
    return ident


def _versions(client, headers, ident, query=""):
    response = client.get(f"{TASKS}/{ident}/versions{query}", headers=headers)
    assert response.status_code == 200, response.get_json()
    return response.get_json()
