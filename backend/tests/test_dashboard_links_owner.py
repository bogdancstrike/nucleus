"""Public and embeddable dashboard links (§25), with expiry and passwords: dashboard links owner."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from src.services.analytics import dashboard_links as service
from tests.patching import patch_package
from tests.dashboard_links_support import (  # noqa: F401
    PREFIX,
    PUBLIC,
    _auth,
    _fresh_limits,
    _link,
    dashboard,
    headers,
)

pytestmark = pytest.mark.database


def test_only_the_owner_with_publish_may_publish(client, monkeypatch, headers, dashboard):
    assert client.post(f"{PREFIX}/api/dashboards/{dashboard}/links", json=[], headers=headers).status_code == 400
    operator = _auth(monkeypatch, "operator", "operator")
    # Not theirs to see.
    assert client.get(f"{PREFIX}/api/dashboards/{dashboard}/links", headers=operator).status_code == 404
    mine = client.post(f"{PREFIX}/api/dashboards", json={"name": f"Operator board {uuid4().hex[:6]}"}, headers=operator)
    assert mine.status_code == 201
    refused = client.post(f"{PREFIX}/api/dashboards/{mine.get_json()['id']}/links", json={}, headers=operator)
    assert refused.status_code == 403
    assert client.get(f"{PREFIX}/api/dashboards/{mine.get_json()['id']}/links",
                      headers=operator).get_json()["can_publish"] is False


def test_both_doors_are_rate_limited(client, headers, dashboard, monkeypatch):
    link = _link(client, headers, dashboard, password="opensesame")
    patch_package(monkeypatch, service, "UNLOCK_LIMIT", 2)
    for _ in range(2):
        client.post(f"{PUBLIC}/{link['token']}/unlock", json={"password": "wrong"})
    limited = client.post(f"{PUBLIC}/{link['token']}/unlock", json={"password": "opensesame"})
    assert limited.status_code == 429
    patch_package(monkeypatch, service, "VIEW_LIMIT", 1)
    client.get(f"{PUBLIC}/{link['token']}", headers={"X-Forwarded-For": "203.0.113.9"})
    assert client.get(f"{PUBLIC}/{link['token']}", headers={"X-Forwarded-For": "203.0.113.9"}).status_code == 429
    assert client.get(f"{PUBLIC}/{link['token']}", headers={"X-Forwarded-For": "203.0.113.10"}).status_code == 200


def test_wrong_passwords_from_many_addresses_still_run_out(client, headers, dashboard, monkeypatch):
    """A new address per guess used to reset the limit; failures count per link."""
    from src.services.analytics.dashboard_links import public_view

    link = _link(client, headers, dashboard, password="opensesame")
    monkeypatch.setattr(public_view, "UNLOCK_LINK_FAILURES", 2)
    for octet in (1, 2):
        wrong = client.post(f"{PUBLIC}/{link['token']}/unlock", json={"password": "wrong"},
                            headers={"X-Forwarded-For": f"198.51.100.{octet}"})
        assert wrong.status_code == 401
    third = client.post(f"{PUBLIC}/{link['token']}/unlock", json={"password": "wrong"},
                        headers={"X-Forwarded-For": "198.51.100.3"})
    assert third.status_code == 429


def test_a_suspended_owners_link_stops_answering(client, headers, dashboard):
    from src.core.data.db import session_scope
    from src.models.identity import User
    from src.services.analytics.dashboard_links import answers

    link = _link(client, headers, dashboard)
    assert client.get(f"{PUBLIC}/{link['token']}/view").status_code == 200
    with session_scope() as session:
        owner = session.scalars(select(User).where(User.username == "admin")).one()
        owner.status = "SUSPENDED"
        session.flush()
        with pytest.raises(Exception) as gone:
            answers._owner_principal(session, owner.id)
        assert getattr(gone.value, "status_code", None) == 410
        session.rollback()


def test_a_widget_that_fails_says_so_in_place(client, headers, dashboard):
    from src.core.data.db import session_scope
    from src.models.personal import DashboardWidget

    with session_scope() as session:
        session.add(DashboardWidget(dashboard_id=dashboard, kind="AREA_CHART", title="Stale period",
                                    config={"entity": "order", "period": "current_month"}, x=0, y=30, width=4,
                                    height=2, position=98))
        session.add(DashboardWidget(dashboard_id=dashboard, kind="REPORT", title="Broken report",
                                    config={}, x=0, y=20, width=4, height=2, position=99))
        session.add(DashboardWidget(dashboard_id=dashboard, kind="REPORT", title="Gone report",
                                    config={"report_id": str(uuid4())}, x=4, y=20, width=4, height=2, position=100))
        session.add(DashboardWidget(dashboard_id=dashboard, kind="KPI", title="Unchosen",
                                    config={}, x=8, y=20, width=4, height=2, position=101))
        session.add(DashboardWidget(dashboard_id=dashboard, kind="CHART", title="Unknown set",
                                    config={"entity": "planet", "chart": "pie"}, x=0, y=22, width=4, height=2, position=102))
    link = _link(client, headers, dashboard)
    body = client.get(f"{PUBLIC}/{link['token']}/view").get_json()
    data = {w["title"]: w["data"] for w in body["widgets"]}
    assert data["Broken report"]["type"] == "error"
    assert data["Gone report"]["type"] == "error"
    assert data["Unchosen"]["type"] == "empty"
    assert data["Unknown set"]["type"] == "error"
    assert data["Stale period"]["type"] == "chart"


def test_a_saved_report_widget_is_drawn_from_the_report(client, headers, dashboard):
    report = client.post(f"{PREFIX}/api/reports", json={
        "name": f"Public report {uuid4().hex[:6]}", "resource_type": "ticket",
        "dimensions": [{"field": "status"}], "metrics": [{"aggregation": "count"}], "visualization": "PIE",
    }, headers=headers)
    assert report.status_code == 201, report.get_json()
    client.post(f"{PREFIX}/api/dashboards/{dashboard}/widgets", json={
        "kind": "REPORT", "title": "Saved", "config": {"report_id": report.get_json()["id"]}}, headers=headers)
    link = _link(client, headers, dashboard)
    saved = next(w for w in client.get(f"{PUBLIC}/{link['token']}/view").get_json()["widgets"] if w["title"] == "Saved")
    assert saved["data"]["type"] == "chart"
    assert saved["data"]["chart"] == "pie"


def test_an_owner_who_left_takes_the_link_with_them(client, headers, dashboard, monkeypatch):
    link = _link(client, headers, dashboard)

    def gone(*_a, **_k):
        raise service._gone("The owner of this dashboard no longer has an account.", "owner_gone")

    patch_package(monkeypatch, service, "_owner_principal", gone)
    response = client.get(f"{PUBLIC}/{link['token']}/view")
    assert response.status_code == 410
    assert response.get_json()["details"]["reason"] == "owner_gone"
