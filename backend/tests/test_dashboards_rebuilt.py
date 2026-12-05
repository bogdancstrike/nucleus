"""Dashboards: a layout of widgets, saved and shared (§45, §67): dashboards rebuilt."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.dashboards_support import DASHBOARDS, PREFIX, scratch  # noqa: F401


@pytest.mark.database
def test_a_saved_chart_becomes_a_widget_without_being_rebuilt(client, monkeypatch, scratch):
    """The point of the referencing kinds (§45).

    A chart composed in the chart builder is a saved report. Pointing a widget
    at it inherits its definition, its sharing and its audit trail; describing
    the same question again in a widget config would be a second copy that
    drifts the first time either is edited.
    """
    dashboard, headers = scratch
    report = client.post(
        f"{PREFIX}/api/reports",
        json={
            "name": f"Widget source {uuid4().hex[:6]}",
            "resource_type": "order",
            "dimensions": ["status"],
            "metrics": [{"aggregation": "count"}],
            "visualization": "bar",
        },
        headers=headers,
    ).get_json()

    try:
        added = client.post(
            f"{DASHBOARDS}/{dashboard['id']}/widgets",
            json={
                "kind": "REPORT",
                "title": "Orders by status",
                "width": 6,
                "height": 2,
                "config": {"report_id": report["id"]},
            },
            headers=headers,
        )
        assert added.status_code == 201, added.get_json()
        assert added.get_json()["widgets"][0]["config"]["report_id"] == report["id"]
    finally:
        client.delete(f"{PREFIX}/api/reports/{report['id']}", headers=headers)
