"""Saved reports (§28, §5): reports report."""

from __future__ import annotations

import pytest

from tests.reports_support import PREFIX, REPORTS, _authenticate, _erase, report  # noqa: F401


def test_reports_need_a_bearer_token(client):
    assert client.get(REPORTS).status_code == 401
    assert client.post(REPORTS, json={"name": "x"}).status_code == 401


@pytest.mark.database
def test_a_report_stores_the_question_and_how_to_draw_it(report):
    assert report["dimensions"] == [{"field": "channel", "granularity": ""}]
    assert report["metrics"] == [{"aggregation": "sum", "field": "total"}]
    assert report["visualization"] == "bar"
    # Private until somebody says otherwise. Nothing is shared by accident.
    assert report["scope"] == "PRIVATE"


@pytest.mark.database
def test_running_a_report_returns_what_the_workspace_would_have_computed(client, monkeypatch, report):
    headers = _authenticate(monkeypatch)

    run = client.post(f"{REPORTS}/{report['id']}/run", headers=headers).get_json()
    direct = client.post(
        f"{PREFIX}/api/analysis/run",
        json={
            "resource_type": "order",
            "dimensions": [{"field": "channel", "granularity": ""}],
            "measures": [{"aggregation": "sum", "field": "total"}],
            "period": "all_time",
        },
        headers=headers,
    ).get_json()

    # The stored definition is the input to the shared compiler, not a second
    # implementation of it.
    assert run["result"]["rows"] == direct["rows"]
    assert run["result"]["totals"] == direct["totals"]
    assert run["report"]["run_count"] == 1


@pytest.mark.database
def test_a_report_cannot_be_saved_with_a_period_the_compiler_would_refuse(client, monkeypatch):
    response = client.post(
        REPORTS,
        json={"name": "Bad period", "resource_type": "order", "period": "since_tuesday"},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert "last_30_days" in response.get_json()["details"]["allowed"]


@pytest.mark.database
def test_a_report_cannot_name_a_picture_the_platform_cannot_paint(client, monkeypatch):
    response = client.post(
        REPORTS,
        json={"name": "Sankey", "resource_type": "order", "visualization": "sankey"},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert "treemap" in response.get_json()["details"]["allowed"]


@pytest.mark.database
def test_a_private_report_is_invisible_to_everybody_else(client, monkeypatch, report):
    manager = _authenticate(monkeypatch, "manager", "manager")

    listed = client.get(REPORTS, headers=manager).get_json()
    assert all(item["id"] != report["id"] for item in listed["items"])
    # Not reachable by direct id either, and the answer does not confirm that
    # it exists (§76).
    assert client.get(f"{REPORTS}/{report['id']}", headers=manager).status_code == 404


@pytest.mark.database
def test_a_public_report_is_readable_by_everyone_and_writable_by_its_owner(client, monkeypatch, report):
    admin = _authenticate(monkeypatch)
    published = client.put(
        f"{REPORTS}/{report['id']}", json={"scope": "PUBLIC"}, headers=admin
    )
    assert published.status_code == 200

    manager = _authenticate(monkeypatch, "manager", "manager")
    assert client.get(f"{REPORTS}/{report['id']}", headers=manager).status_code == 200

    # Readable, and still not theirs to change.
    refused = client.put(
        f"{REPORTS}/{report['id']}", json={"name": "Mine now"}, headers=manager
    )
    assert refused.status_code == 403
    assert client.delete(f"{REPORTS}/{report['id']}", headers=manager).status_code == 403


@pytest.mark.database
def test_a_member_who_wants_their_own_version_duplicates_it(client, monkeypatch, report):
    admin = _authenticate(monkeypatch)
    client.put(f"{REPORTS}/{report['id']}", json={"scope": "PUBLIC"}, headers=admin)

    manager = _authenticate(monkeypatch, "manager", "manager")
    copy = client.post(f"{REPORTS}/{report['id']}/duplicate", headers=manager)

    assert copy.status_code == 201
    body = copy.get_json()
    try:
        # Theirs, and private — a duplicate that inherited the audience would
        # publish somebody else's reading list on their behalf.
        assert body["scope"] == "PRIVATE"
        assert body["can_edit"] is True
        assert body["name"].endswith("(copy)")
        assert body["metrics"] == report["metrics"]
    finally:
        _erase(body["id"])
