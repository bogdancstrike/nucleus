"""Dashboards (§45, §67): the edits around a layout: dashboards editing widgets."""

from __future__ import annotations

import pytest

from tests.dashboards_editing_support import DASHBOARDS, MISSING, _authenticate, _create  # noqa: F401

pytestmark = pytest.mark.database


def test_one_widget_is_changed_moved_and_removed(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _create(client, headers, widgets=[{"kind": "KPI"}, {"kind": "LIST"}])
    kpi = next(item for item in board["widgets"] if item["kind"] == "KPI")
    url = f"{DASHBOARDS}/{board['id']}/widgets/{kpi['id']}"

    for payload in (
        {"title": ""},
        {"kind": "NOPE"},
        {"width": "wide"},
        {"width": 0},
        {"height": 99},
        {"x": -1},
        {"x": 11, "width": 4},
        ["not-an-object"],
    ):
        response = client.put(url, json=payload, headers=headers)
        assert response.status_code == 400, (payload, response.get_data(as_text=True))

    changed = client.put(
        url,
        json={"title": "Open work", "subtitle": "right now", "width": 6, "x": 0, "y": 0},
        headers=headers,
    )
    assert changed.status_code == 200, changed.get_data(as_text=True)
    edited = next(item for item in changed.get_json()["widgets"] if item["id"] == kpi["id"])
    assert edited["title"] == "Open work" and edited["width"] == 6
    assert edited["subtitle"] == "right now"

    missing = client.put(
        f"{DASHBOARDS}/{board['id']}/widgets/{MISSING}", json={"title": "x"}, headers=headers
    )
    assert missing.status_code == 404

    removed = client.delete(url, headers=headers)
    assert removed.status_code == 200
    assert kpi["id"] not in {item["id"] for item in removed.get_json()["widgets"]}


def test_an_arrangement_names_only_widgets_on_the_dashboard(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _create(client, headers, widgets=[{"kind": "KPI"}])
    url = f"{DASHBOARDS}/{board['id']}/arrange"
    assert client.put(url, json={"widgets": []}, headers=headers).status_code == 400
    assert client.put(url, json={"widgets": ["x"]}, headers=headers).status_code == 400
    assert client.put(url, json={"widgets": [{"id": MISSING}]}, headers=headers).status_code == 400


def test_a_module_the_role_cannot_open_cannot_be_added():
    """Adding a card that could only ever say "forbidden" is refused up front."""
    from src.core.http.errors import ValidationError
    from src.services.analytics import dashboards

    class Reader:
        def can(self, *_permissions):
            return False

    with pytest.raises(ValidationError) as refused:
        dashboards._config({}, kind="MAIL", principal=Reader())
    assert refused.value.details["permission"] == "mail.access"
    # A module that needs nothing beyond signing in is always allowed.
    assert dashboards._config({"unread_only": 1}, kind="NOTIFICATIONS", principal=Reader()) == {
        "unread_only": True
    }
