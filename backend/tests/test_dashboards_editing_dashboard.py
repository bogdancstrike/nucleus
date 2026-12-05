"""Dashboards (§45, §67): the edits around a layout: dashboards editing dashboard."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.dashboards_editing_support import DASHBOARDS, MISSING, _authenticate, _create  # noqa: F401

pytestmark = pytest.mark.database


def test_a_dashboard_starts_with_the_widgets_it_was_asked_for(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _create(
        client,
        headers,
        description="what the week looks like",
        icon="chart",
        filters={"period": "7d"},
        widgets=[
            {"kind": "kpi", "config": {"entity": "task"}},
            {"kind": "KPI"},
            {"kind": "KPI"},
            {"kind": "KPI"},
            {"kind": "BAR_CHART", "title": "Wrapped onto the next row"},
            {"kind": "CALENDAR", "config": {"days": "999", "ignored": True}},
            {"kind": "TASKS", "config": {"mine": 1, "status": "open", "board_id": MISSING}},
            {"kind": "EXPLORER", "config": {"entity": "ticket"}},
            {"kind": "REPORT", "config": {"report_id": MISSING}},
            {"kind": "SEARCH", "config": {"search_id": ""}},
        ],
    )
    widgets = sorted(body["widgets"], key=lambda item: item["position"])
    assert [item["kind"] for item in widgets][:2] == ["KPI", "KPI"]
    # Laid out left to right, wrapping when the row is full.
    assert len({(item["x"], item["y"]) for item in widgets}) == len(widgets)
    assert max(item["y"] for item in widgets) > 0
    calendar = next(item for item in widgets if item["kind"] == "CALENDAR")
    assert calendar["config"] == {"days": 365}, "clamped, and unknown keys dropped"
    tasks = next(item for item in widgets if item["kind"] == "TASKS")
    assert tasks["config"] == {"board_id": MISSING, "mine": True, "status": "open"}
    search = next(item for item in widgets if item["kind"] == "SEARCH")
    assert "search_id" not in search["config"]


@pytest.mark.parametrize(
    "payload",
    [
        {"widgets": "not-a-list"},
        {"widgets": [{"kind": "KPI"}] * 40},
        {"widgets": ["not-an-object"]},
        {"widgets": [{"kind": "SPARKLER"}]},
        {"widgets": [{"kind": "ACTIVITY", "config": {"entity": "task"}}]},
        {"widgets": [{"kind": "REPORT", "config": {"entity": "task"}}]},
        {"widgets": [{"kind": "REPORT", "config": {"report_id": "nope"}}]},
        {"widgets": [{"kind": "KPI", "config": {"filters": "status=open"}}]},
        {"widgets": [{"kind": "CALENDAR", "config": {"days": "a week"}}]},
        {"widgets": [{"kind": "EXPLORER", "config": {"entity": "no-such-dataset"}}]},
        {"filters": "not-an-object"},
        {"name": "  "},
    ],
)
def test_a_dashboard_with_an_impossible_start_is_refused(client, monkeypatch, payload):
    headers = _authenticate(monkeypatch)
    body = {"name": f"Refused {uuid4().hex[:6]}", **payload}
    response = client.post(DASHBOARDS, json=body, headers=headers)
    assert response.status_code in (400, 403, 404), response.get_data(as_text=True)


def test_a_body_that_is_not_an_object_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    assert client.post(DASHBOARDS, json=["x"], headers=headers).status_code == 400


def test_a_copy_is_private_carries_the_widgets_and_takes_a_free_name(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    name = f"Original {uuid4().hex[:6]}"
    original = _create(client, headers, name=name, widgets=[{"kind": "KPI"}, {"kind": "LIST"}])

    first = client.post(f"{DASHBOARDS}/{original['id']}/duplicate", headers=headers)
    assert first.status_code == 201, first.get_data(as_text=True)
    copy = first.get_json()
    assert copy["name"] == f"{name} (2)"
    assert copy["scope"] == "PRIVATE"
    assert sorted(w["kind"] for w in copy["widgets"]) == ["KPI", "LIST"]

    second = client.post(f"{DASHBOARDS}/{original['id']}/duplicate", headers=headers).get_json()
    assert second["name"] == f"{name} (3)"

    # Somebody else's copy keeps the original name: it is theirs, and they
    # have nothing called that yet.
    shared = client.put(
        f"{DASHBOARDS}/{original['id']}", json={"scope": "PUBLIC"}, headers=headers
    )
    assert shared.status_code == 200, shared.get_data(as_text=True)
    # `_authenticate` patches token verification itself, so from here every
    # request is the manager's.
    manager = _authenticate(monkeypatch, "manager", "manager")
    adopted = client.post(f"{DASHBOARDS}/{original['id']}/duplicate", headers=manager)
    assert adopted.status_code == 201, adopted.get_data(as_text=True)
    assert adopted.get_json()["name"] == name
    client.delete(f"{DASHBOARDS}/{adopted.get_json()['id']}", headers=manager)


def test_a_dashboard_is_edited_in_place(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _create(client, headers)
    response = client.put(
        f"{DASHBOARDS}/{board['id']}",
        json={
            "description": "",
            "icon": "",
            "is_home": False,
            "member_ids": [],
            "filters": None,
        },
        headers=headers,
    )
    assert response.status_code == 200, response.get_data(as_text=True)
    body = response.get_json()
    assert body["description"] is None and body["is_home"] is False
