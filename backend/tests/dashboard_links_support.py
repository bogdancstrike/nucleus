"""Shared fixtures and helpers for the dashboard links tests."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.config import Config
from src.core.data import cache
from src.services.analytics import dashboard_links as service
from tests.conftest import persona_claims
from tests.patching import patch_package


PREFIX = Config.API_PREFIX


PUBLIC = f"{PREFIX}/public/dashboards"


def _auth(monkeypatch, username: str = "admin", role: str = "administrator") -> dict[str, str]:
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _t: persona_claims(username, role, sid=f"links-{username}"))
    return {"Authorization": f"Bearer links-{username}"}


@pytest.fixture(autouse=True)
def _fresh_limits(monkeypatch):
    service._local_counts.clear()
    patch_package(monkeypatch, cache, "incr", lambda *_a, **_k: 0)


@pytest.fixture()
def headers(monkeypatch):
    return _auth(monkeypatch)


@pytest.fixture()
def dashboard(client, headers):
    """A dashboard of the admin's with one widget of every published shape, and one private."""
    made = client.post(f"{PREFIX}/api/dashboards", json={"name": f"Public probe {uuid4().hex[:6]}"}, headers=headers)
    assert made.status_code == 201, made.get_json()
    ident = made.get_json()["id"]
    widgets = [
        {"kind": "KPI", "title": "Tickets", "config": {"entity": "ticket"}},
        {"kind": "ANALYTICS", "title": "Orders", "config": {"entity": "order"}},
        {"kind": "BAR_CHART", "title": "By status", "config": {"entity": "ticket"}},
        {"kind": "LINE_CHART", "title": "Over time", "config": {"entity": "order", "aggregation": "sum", "measure": "total"}},
        {"kind": "AREA_CHART", "title": "Odd period", "config": {"entity": "order"}},
        {"kind": "HEATMAP", "title": "Heat", "config": {"entity": "ticket"}},
        {"kind": "TABLE", "title": "Latest", "config": {"entity": "customer"}},
        {"kind": "LIST", "title": "Newest", "config": {"entity": "task"}},
        {"kind": "MAIL", "title": "My mail", "config": {}},
    ]
    for widget in widgets:
        response = client.post(f"{PREFIX}/api/dashboards/{ident}/widgets", json=widget, headers=headers)
        assert response.status_code == 201, (widget, response.get_json())
    return ident


def _link(client, headers, dashboard, **body):
    response = client.post(f"{PREFIX}/api/dashboards/{dashboard}/links", json=body, headers=headers)
    assert response.status_code == 201, response.get_json()
    return response.get_json()
