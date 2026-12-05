"""Dashboards: a layout of widgets, saved and shared (§45, §67): dashboards widget kinds."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.dashboards_support import DASHBOARDS, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_dashboard_can_be_created_already_holding_something(client, monkeypatch):
    """A dashboard is created *in order to hold* something.

    An empty one is a thing somebody then has to furnish, and a create flow
    that ends on an empty grid has stopped one step short. Laid out by the same
    rule the grid's compaction uses, so the result is tidy without anybody
    dragging.
    """
    headers = _authenticate(monkeypatch)
    created = client.post(
        DASHBOARDS,
        json={
            "name": f"Populated {uuid4().hex[:6]}",
            "widgets": [
                {"kind": "KPI", "title": "Open tickets", "config": {"entity": "ticket"}},
                {"kind": "KPI", "title": "Revenue", "config": {"entity": "order"}},
                {"kind": "KPI", "config": {"entity": "task"}},
                {"kind": "KPI", "config": {"entity": "project"}},
                {"kind": "ALERTS", "config": {}},
                {"kind": "BAR_CHART", "config": {"entity": "ticket"}},
            ],
        },
        headers=headers,
    )
    assert created.status_code == 201, created.get_json()
    body = created.get_json()

    try:
        assert body["widget_count"] == 6
        widgets = body["widgets"]
        # Four three-column tiles fill the first row, then the row advances by
        # the tallest widget in it rather than by the last one placed.
        assert [w["x"] for w in widgets[:4]] == [0, 3, 6, 9]
        assert all(w["y"] == 0 for w in widgets[:4])
        assert widgets[4]["y"] == 1

        # A widget with no title gets one that names its subject rather than
        # its shape: a card headed "KPI" says nothing.
        assert widgets[2]["title"] == "Headline number"

        # And the listing says *what* it holds, not only how much.
        listed = next(
            item
            for item in client.get(DASHBOARDS, headers=headers).get_json()["items"]
            if item["id"] == body["id"]
        )
        assert listed["widget_kinds"] == ["ALERTS", "BAR_CHART", "KPI"]
    finally:
        client.delete(f"{DASHBOARDS}/{body['id']}", headers=headers)


@pytest.mark.database
def test_creating_with_a_kind_the_platform_cannot_draw_creates_nothing(client, monkeypatch):
    """All or nothing: a dashboard half-built from a bad request is worse than
    a request that failed."""
    headers = _authenticate(monkeypatch)
    name = f"Refused {uuid4().hex[:6]}"
    response = client.post(
        DASHBOARDS,
        json={"name": name, "widgets": [{"kind": "KPI", "config": {"entity": "task"}},
                                        {"kind": "SANKEY", "config": {}}]},
        headers=headers,
    )
    assert response.status_code == 400
    assert "KPI" in response.get_json()["details"]["allowed"]

    listed = client.get(DASHBOARDS, headers=headers).get_json()["items"]
    assert name not in {item["name"] for item in listed}


def test_every_kind_declares_a_size_and_a_name():
    """The picker offers what the server accepts, at the size it will get.

    A kind added to `WIDGET_KINDS` without either is one the create flow lays
    out at a guessed size under a heading that names its shape.
    """
    from src.services.analytics.dashboards import _TITLES, DEFAULT_SIZES, WIDGET_KINDS

    assert WIDGET_KINDS - set(DEFAULT_SIZES) == frozenset()
    assert WIDGET_KINDS - set(_TITLES) == frozenset()
    for kind, (width, height) in DEFAULT_SIZES.items():
        assert 1 <= width <= 12, kind
        assert 1 <= height <= 8, kind
