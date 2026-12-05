"""Saved reports (§28, §5): reports building."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.reports_support import (  # noqa: F401
    REPORTS,
    _authenticate,
    _erase,
    report,
)


@pytest.mark.database
def test_reading_reports_and_building_them_are_different_permissions(client, monkeypatch):
    # An analyst reads and builds; a viewer reads and cannot build.
    _authenticate(monkeypatch)
    monkeypatch.setattr(
        "src.core.auth.users.permissions_for", lambda *_args: {"records.view", "reports.view"}
    )

    response = client.post(
        REPORTS,
        json={"name": "Not mine to build", "resource_type": "order"},
        headers={"Authorization": "Bearer reports-user-viewer"},
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["reports.manage"]


@pytest.mark.database
def test_deleting_a_report_answers_with_json_the_client_can_read(client, monkeypatch):
    """The response, not only the row.

    The route converter hands the handler a `UUID`, and echoing it back
    unconverted is a 500 *after* the delete has committed — a request that
    reports failure having succeeded, which is the worst of both.
    """
    headers = _authenticate(monkeypatch)
    created = client.post(
        REPORTS, json={"name": "Deletable", "resource_type": "order"}, headers=headers
    ).get_json()

    response = client.delete(f"{REPORTS}/{created['id']}", headers=headers)

    assert response.status_code == 200
    assert response.get_json() == {"deleted": True, "id": created["id"]}
    assert client.get(f"{REPORTS}/{created['id']}", headers=headers).status_code == 404
    _erase(created["id"])


@pytest.mark.database
def test_a_missing_report_is_a_404(client, monkeypatch):
    assert client.get(f"{REPORTS}/{uuid4()}", headers=_authenticate(monkeypatch)).status_code == 404


@pytest.mark.database
def test_every_kind_the_renderer_themes_can_be_saved(client, monkeypatch):
    """The list a builder offers and the list a report may name are one list.

    A kind the chart renderer draws but the store refuses is a picture somebody
    can compose, preview and then fail to keep — which is worse than not
    offering it, because the work is lost at the last step.
    """
    from src.services.analytics.reports import VISUALIZATIONS

    # `table` is the one entry that is not a chart: a saved analysis read as
    # rows rather than drawn. Everything else has a renderer.
    drawn = VISUALIZATIONS - {"table"}
    assert drawn == {
        "bar", "hbar", "line", "area", "pie", "multi-line", "stacked-area",
        "stacked-bar", "stacked-hbar", "treemap", "funnel", "scatter",
        "heatmap", "radar", "gauge",
    }

    body = client.get(REPORTS, headers=_authenticate(monkeypatch)).get_json()
    assert set(body["visualizations"]) == VISUALIZATIONS
