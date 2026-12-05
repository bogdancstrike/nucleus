"""Anomaly alerts (§22): watch a metric and notify on a spike or a drop: metric watches watch."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.core.utils.clock import now
from tests.metric_watches_support import BASE, _auth, spike  # noqa: F401


@pytest.mark.database
def test_a_silenced_watch_records_but_stays_quiet(client, monkeypatch, spike):
    headers = _auth(monkeypatch)
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.platform import Notification
    from src.models.records_analytics import MetricAnomaly

    watch = client.post(f"{BASE}/watches", json={
        "name": "Snoozed probe", "dataset": "ticket", "granularity": "hour", "sensitivity": "high",
        "filters": {"priority": "CRITICAL"},
    }, headers=headers).get_json()
    snoozed = client.post(f"{BASE}/watches/{watch['id']}/silence", json={"hours": 4}, headers=headers).get_json()
    assert snoozed["snoozed_until"]
    with session_scope() as session:
        session.query(MetricAnomaly).filter(MetricAnomaly.watch_id == watch["id"]).delete()
    client.post(f"{BASE}/watches/{watch['id']}/evaluate", headers=headers)
    with session_scope() as session:
        rows = session.scalars(select(MetricAnomaly).where(MetricAnomaly.watch_id == watch["id"])).all()
        assert rows and all(r.suppressed_reason == "snoozed" and not r.notified for r in rows if r.status == "OPEN")
        assert not session.scalars(select(Notification).where(Notification.group_key == f"anomaly:{watch['id']}")).all()

    muted = client.post(f"{BASE}/watches/{watch['id']}/silence", json={"muted": True}, headers=headers).get_json()
    assert muted["muted"] is True
    with session_scope() as session:
        session.query(MetricAnomaly).filter(MetricAnomaly.watch_id == watch["id"]).delete()
    client.post(f"{BASE}/watches/{watch['id']}/evaluate", headers=headers)
    with session_scope() as session:
        reasons = {r.suppressed_reason for r in session.scalars(
            select(MetricAnomaly).where(MetricAnomaly.watch_id == watch["id"], MetricAnomaly.status == "OPEN"))}
        assert reasons == {"muted"}

    until = (now() + timedelta(days=1)).isoformat()
    assert client.post(f"{BASE}/watches/{watch['id']}/silence", json={"until": until}, headers=headers).get_json()["snoozed_until"]
    cleared = client.post(f"{BASE}/watches/{watch['id']}/silence", json={"clear": True}, headers=headers).get_json()
    assert cleared["muted"] is False and cleared["snoozed_until"] is None
    for bad in ({"hours": "x"}, {"hours": 0}, {"until": "soon"}, {"until": "2001-01-01T00:00:00"}):
        assert client.post(f"{BASE}/watches/{watch['id']}/silence", json=bad, headers=headers).status_code == 400
    assert client.post(f"{BASE}/watches/{watch['id']}/silence", json=[], headers=headers).status_code == 400


@pytest.mark.database
def test_editing_deleting_and_permissions(client, monkeypatch):
    headers = _auth(monkeypatch)
    watch = client.post(f"{BASE}/watches", json={
        "name": "Revenue probe", "dataset": "order", "measure": "sum", "measure_field": "total",
        "granularity": "week", "method": "seasonal",
    }, headers=headers).get_json()
    assert watch["measure_field"] == "total"
    renamed = client.put(f"{BASE}/watches/{watch['id']}", json={"name": "Revenue probe 2", "enabled": False},
                         headers=headers).get_json()
    assert renamed["name"] == "Revenue probe 2" and renamed["enabled"] is False
    recounted = client.put(f"{BASE}/watches/{watch['id']}", json={"measure": "count", "window": 10}, headers=headers)
    assert recounted.get_json()["measure_field"] is None
    assert client.put(f"{BASE}/watches/{watch['id']}", json={"measure": "sum", "measure_field": "status"},
                      headers=headers).status_code == 400
    assert client.get(f"{BASE}/watches/{watch['id']}", headers=headers).get_json()["window"] == 10

    viewer = _auth(monkeypatch, "user", "viewer")
    assert client.get(f"{BASE}/watches/{watch['id']}", headers=viewer).status_code == 200
    assert client.post(f"{BASE}/watches", json={"name": "x", "dataset": "ticket"}, headers=viewer).status_code == 403
    assert client.delete(f"{BASE}/watches/{watch['id']}", headers=viewer).status_code == 403
    assert client.post(f"{BASE}/run", headers=viewer).status_code == 403

    headers = _auth(monkeypatch)
    assert client.delete(f"{BASE}/watches/{watch['id']}", headers=headers).get_json()["deleted"] is True
    assert client.get(f"{BASE}/watches/{watch['id']}", headers=headers).status_code == 404
    assert client.get(f"{BASE}/watches/{watch['id']}/chart?points=x", headers=headers).status_code == 404


@pytest.mark.database
def test_run_all_is_a_recorded_job(client, monkeypatch):
    body = client.post(f"{BASE}/run", headers=_auth(monkeypatch)).get_json()
    assert body["status"] == "SUCCEEDED"
    assert body["watches"] >= 0


@pytest.mark.database
def test_a_broken_watch_reports_its_error(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.records_analytics import MetricWatch

    headers = _auth(monkeypatch)
    watch = client.post(f"{BASE}/watches", json={"name": "Breaks", "dataset": "ticket"}, headers=headers).get_json()
    with session_scope() as session:
        row = session.get(MetricWatch, watch["id"])
        row.measure, row.measure_field = "sum", "subject"
    result = client.post(f"{BASE}/watches/{watch['id']}/evaluate", headers=headers).get_json()
    assert result["status"] == "ERROR"
    assert "number field" in result["error"]
    listed = client.get(f"{BASE}/watches?q=Breaks", headers=headers).get_json()
    assert listed["items"][0]["sparkline"] == []
    chart = client.get(f"{BASE}/watches/{watch['id']}/chart", headers=headers)
    assert chart.status_code == 400


@pytest.mark.database
def test_a_dataset_without_data_is_no_data(client, monkeypatch):
    headers = _auth(monkeypatch)
    watch = client.post(f"{BASE}/watches", json={
        "name": "Nothing probe", "dataset": "ticket", "filters": {"subject": "zz-no-ticket-has-this"},
    }, headers=headers).get_json()
    assert watch["last_status"] == "NO_DATA"
