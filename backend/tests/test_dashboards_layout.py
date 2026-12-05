"""Dashboards: a layout of widgets, saved and shared (§45, §67): dashboards layout."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.dashboards_support import DASHBOARDS, scratch  # noqa: F401


@pytest.mark.database
def test_a_widget_may_be_created_before_it_has_a_subject(client, scratch):
    """The create flow picks *shapes*, and each is filled in on the grid.

    Requiring a dataset up front would mean choosing thirteen datasets in a
    modal before seeing a single card. So an unconfigured widget is stored, and
    the card says in place that it still needs a subject (§34).
    """
    dashboard, headers = scratch

    placeholder = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={"kind": "KPI", "title": "Nothing yet", "config": {}},
        headers=headers,
    )
    assert placeholder.status_code == 201, placeholder.get_json()
    assert placeholder.get_json()["widgets"][0]["config"] == {}

    # What *is* named still has to be askable: a dataset that does not exist is
    # refused whether it arrives now or later.
    nonsense = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={"kind": "KPI", "title": "Wrong", "config": {"entity": "invoice"}},
        headers=headers,
    )
    assert nonsense.status_code == 400
    assert "available" in nonsense.get_json()["details"]


    # An alert strip is a platform-wide feed; naming a dataset on one is a
    # config that would be silently ignored.
    spurious = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={"kind": "ALERTS", "title": "Alerts", "config": {"entity": "task"}},
        headers=headers,
    )
    assert spurious.status_code == 400

    plain = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={"kind": "ALERTS", "title": "Alerts", "config": {}},
        headers=headers,
    )
    assert plain.status_code == 201


@pytest.mark.database
def test_a_kind_the_platform_cannot_draw_is_refused_with_the_list(client, scratch):
    dashboard, headers = scratch

    response = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={"kind": "SANKEY", "title": "Flow", "config": {"entity": "order"}},
        headers=headers,
    )
    assert response.status_code == 400
    assert "KPI" in response.get_json()["details"]["allowed"]


@pytest.mark.database
def test_one_drag_saves_the_whole_layout(client, scratch):
    """Dragging a widget reflows the ones around it; five separate writes let a
    reader reload between them and find a layout that never existed."""
    dashboard, headers = scratch
    for index in range(2):
        client.post(
            f"{DASHBOARDS}/{dashboard['id']}/widgets",
            json={"kind": "KPI", "title": f"Tile {index}", "x": index * 3, "width": 3,
                  "height": 1, "config": {"entity": "task"}},
            headers=headers,
        )

    current = client.get(f"{DASHBOARDS}/{dashboard['id']}", headers=headers).get_json()
    swapped = [
        {"id": current["widgets"][1]["id"], "x": 0, "y": 0, "width": 3, "height": 1},
        {"id": current["widgets"][0]["id"], "x": 3, "y": 0, "width": 3, "height": 1},
    ]

    response = client.put(
        f"{DASHBOARDS}/{dashboard['id']}/arrange", json={"widgets": swapped}, headers=headers
    )
    assert response.status_code == 200

    after = client.get(f"{DASHBOARDS}/{dashboard['id']}", headers=headers).get_json()
    assert [widget["title"] for widget in after["widgets"]] == ["Tile 1", "Tile 0"]
    assert [widget["x"] for widget in after["widgets"]] == [0, 3]


@pytest.mark.database
def test_arranging_a_widget_from_another_dashboard_is_refused(client, scratch):
    dashboard, headers = scratch
    response = client.put(
        f"{DASHBOARDS}/{dashboard['id']}/arrange",
        json={"widgets": [{"id": str(uuid4()), "x": 0, "y": 0, "width": 3, "height": 1}]},
        headers=headers,
    )
    assert response.status_code == 400
    assert "dashboard" in response.get_json()["details"]
