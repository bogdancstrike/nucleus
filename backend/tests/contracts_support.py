"""Shared fixtures and helpers for the contracts tests."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.config import Config
from src.core.utils.clock import now
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


BASE = f"{PREFIX}/api/contracts"


def _auth(monkeypatch, username: str = "admin", role: str = "administrator") -> dict[str, str]:
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _t: persona_claims(username, role, sid=f"contracts-{username}"))
    return {"Authorization": f"Bearer contracts-{username}"}


def _customer_id(client, headers) -> str:
    body = client.post(f"{PREFIX}/api/explorer/query", json={
        "resource_type": "customer", "columns": ["name"], "page_size": 1, "sort": "name", "order": "asc",
    }, headers=headers).get_json()
    return body["items"][0]["id"]


@pytest.fixture()
def headers(monkeypatch):
    return _auth(monkeypatch)


@pytest.fixture()
def contract(client, headers):
    today = now().date()
    response = client.post(BASE, json={
        "title": "Probe renewal", "customer_id": _customer_id(client, headers), "value": "48000",
        "start_date": (today - timedelta(days=300)).isoformat(),
        "end_date": (today + timedelta(days=65)).isoformat(),
        "terms": "Annual", "billing": "annual",
    }, headers=headers)
    assert response.status_code == 201, response.get_json()
    return response.get_json()
