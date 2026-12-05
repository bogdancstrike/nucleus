"""Dashboards: a layout of widgets, saved and shared (§45, §67): dashboards widgets."""

from __future__ import annotations

import pytest

from tests.dashboards_support import DASHBOARDS, _authenticate, scratch  # noqa: F401


def test_dashboards_need_a_bearer_token(client):
    assert client.get(DASHBOARDS).status_code == 401
    assert client.post(DASHBOARDS, json={}).status_code == 401


@pytest.mark.database
def test_the_listing_publishes_what_a_builder_may_offer(client, monkeypatch):
    """A builder that offers a widget kind the server refuses is a builder
    whose last step fails."""
    body = client.get(DASHBOARDS, headers=_authenticate(monkeypatch)).get_json()

    assert body["columns"] == 12
    assert "KPI" in body["widget_kinds"]
    assert "AREA_CHART" in body["widget_kinds"]
    # Only the datasets this reader may actually read, so a widget cannot be
    # pointed at one that would always answer forbidden.
    assert {item["key"] for item in body["datasets"]} >= {"task", "ticket", "order"}


@pytest.mark.database
def test_a_widget_is_placed_where_it_was_dropped_and_reads_back_the_same(client, scratch):
    dashboard, headers = scratch

    added = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={
            "kind": "BAR_CHART",
            "title": "Tickets by severity",
            "x": 6,
            "y": 2,
            "width": 6,
            "height": 3,
            "config": {"entity": "ticket", "dimension": "severity", "period": "last_30_days"},
        },
        headers=headers,
    )
    assert added.status_code == 201, added.get_json()

    widgets = added.get_json()["widgets"]
    assert len(widgets) == 1
    assert widgets[0]["x"] == 6
    assert widgets[0]["width"] == 6
    # The question travels with the card: this service stores it and the
    # analysis endpoint answers it.
    assert widgets[0]["config"]["entity"] == "ticket"
    assert widgets[0]["config"]["dimension"] == "severity"


@pytest.mark.database
def test_a_widget_nobody_placed_lands_under_the_others_not_on_top_of_them(client, scratch):
    """Adding a card must not rearrange the cards already there.

    Every caller that is not a drag sends no geometry: the widget drawer, and
    "add this saved chart to a dashboard" from the reports page. Those used to
    land at `(0, 0)` — on top of the first card — and the grid's vertical
    compaction then pushed the whole dashboard down a row to make room. The
    reader arranged that layout; adding something to the bottom of it is not a
    licence to move the rest.
    """
    dashboard, headers = scratch

    def add(title: str) -> dict:
        added = client.post(
            f"{DASHBOARDS}/{dashboard['id']}/widgets",
            json={"kind": "BAR_CHART", "title": title, "config": {"entity": "ticket"}},
            headers=headers,
        )
        assert added.status_code == 201, added.get_json()
        return added.get_json()

    first = add("First")["widgets"][0]
    assert (first["x"], first["y"]) == (0, 0)

    widgets = {w["title"]: w for w in add("Second")["widgets"]}
    # Below the first, by exactly its height, and the first has not moved.
    assert (widgets["First"]["x"], widgets["First"]["y"]) == (0, 0)
    assert widgets["Second"]["x"] == 0
    assert widgets["Second"]["y"] == first["y"] + first["height"]

    # A caller that *does* say where it goes still gets what it asked for.
    dropped = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={"kind": "KPI", "title": "Dropped", "x": 6, "y": 0, "config": {"entity": "ticket"}},
        headers=headers,
    ).get_json()
    placed = next(w for w in dropped["widgets"] if w["title"] == "Dropped")
    assert (placed["x"], placed["y"]) == (6, 0)


@pytest.mark.database
def test_a_widget_that_would_hang_off_the_grid_is_refused_not_clamped(client, scratch):
    """A card silently narrowed on save is a layout the reader did not choose
    and cannot undo."""
    dashboard, headers = scratch

    response = client.post(
        f"{DASHBOARDS}/{dashboard['id']}/widgets",
        json={"kind": "KPI", "title": "Too wide", "x": 9, "width": 6,
              "config": {"entity": "task"}},
        headers=headers,
    )
    assert response.status_code == 400
    details = response.get_json()["details"]
    assert details["x"] == 9 and details["width"] == 6 and details["columns"] == 12
