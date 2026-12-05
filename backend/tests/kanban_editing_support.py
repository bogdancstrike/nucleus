"""Shared fixtures and helpers for the kanban editing tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


API = f"{PREFIX}/api/kanban"


BOARDS = f"{API}/boards"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"kanban-edit-{username}"),
    )
    return {"Authorization": f"Bearer kanban-edit-{username}"}


def _board(client, headers, **overrides):
    payload = {"name": "Editing board", "scope": "PRIVATE"}
    payload.update(overrides)
    response = client.post(BOARDS, json=payload, headers=headers)
    assert response.status_code == 201, response.get_data(as_text=True)
    return response.get_json()


def _open(client, headers, board_id, **params):
    response = client.get(f"{BOARDS}/{board_id}", query_string=params, headers=headers)
    assert response.status_code == 200, response.get_data(as_text=True)
    return response.get_json()


def _card(client, headers, board_id, **overrides):
    payload = {"title": "A piece of work", "kind": "TASK"}
    payload.update(overrides)
    response = client.post(f"{BOARDS}/{board_id}/cards", json=payload, headers=headers)
    assert response.status_code == 201, response.get_data(as_text=True)
    return response.get_json()


def _titles(body) -> set[str]:
    return {card["title"] for lane in body["lanes"] for card in lane["cards"]}


def _me(client, headers) -> str:
    return client.get(f"{PREFIX}/api/me", headers=headers).get_json()["user"]["id"]
