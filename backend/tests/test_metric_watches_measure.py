"""Anomaly alerts (§22): watch a metric and notify on a spike or a drop: metric watches measure."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.services.analytics import metric_watches as service
from tests.metric_watches_support import BASE, _auth, spike  # noqa: F401


def test_a_measure_must_be_a_number_of_the_dataset():
    from src.core.http.errors import ValidationError

    with pytest.raises(ValidationError):
        service._check_measure({"dataset": "order", "measure": "sum", "measure_field": "status", "filters": {}})
    with pytest.raises(ValidationError):
        service._check_measure({"dataset": "order", "measure": "count", "filters": {"planet": "x"}})
    config = {"dataset": "order", "measure": "count", "measure_field": "total",
              "filters": {"total_min": 5, "status__in": "PENDING", "q": "x"}}
    service._check_measure(config)
    assert config["measure_field"] is None


@pytest.mark.database
def test_alerts_need_a_token(client):
    assert client.get(f"{BASE}/watches").status_code == 401


@pytest.mark.database
def test_the_catalogue_names_what_a_watch_may_ask(client, monkeypatch):
    body = client.get(f"{BASE}/catalogue", headers=_auth(monkeypatch)).get_json()
    tickets = next(d for d in body["datasets"] if d["key"] == "ticket")
    assert tickets["default_date"] == "created_at"
    assert any(f["name"] == "priority" for f in tickets["filters"])
    assert body["can_manage"] is True
    assert set(body["granularities"]) == {"hour", "day", "week"}


@pytest.mark.database
def test_a_spike_fires_records_and_notifies(client, monkeypatch, spike):
    headers = _auth(monkeypatch)
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.content import EmailMessage
    from src.models.identity import User
    from src.models.platform import Notification

    with session_scope() as session:
        manager_id = str(session.scalars(select(User).where(User.username == "manager")).first().id)
    preview = client.post(f"{BASE}/preview", json={
        "dataset": "ticket", "granularity": "hour", "sensitivity": "high", "filters": {"priority": "CRITICAL"},
    }, headers=headers).get_json()
    assert preview["flagged"] >= 1
    assert preview["threshold"] == 2.2

    made = client.post(f"{BASE}/watches", json={
        "name": "Critical tickets per hour (probe)", "dataset": "ticket", "granularity": "hour",
        "sensitivity": "high", "filters": {"priority": "CRITICAL"}, "channels": ["in_app", "email"],
        "recipient_ids": [manager_id], "window": 12,
    }, headers=headers)
    assert made.status_code == 201, made.get_json()
    watch = made.get_json()
    # The backfill on create records history without telling anybody.
    assert watch["last_status"] == "ANOMALY"
    chart = client.get(f"{BASE}/watches/{watch['id']}/chart?points=24", headers=headers).get_json()
    assert len(chart["points"]) == 24
    assert chart["points"][-1]["unusual"] is True
    assert chart["anomalies"][-1]["direction"] == "up"
    with session_scope() as session:
        assert not session.scalars(select(Notification).where(Notification.group_key == f"anomaly:{watch['id']}")).all()

    # Evaluated again after the history is cleared, it fires and tells people.
    from src.models.records_analytics import MetricAnomaly

    with session_scope() as session:
        session.query(MetricAnomaly).filter(MetricAnomaly.watch_id == watch["id"]).delete()
    fired = client.post(f"{BASE}/watches/{watch['id']}/evaluate", headers=headers).get_json()
    assert fired["new"] >= 1
    assert fired["status"] == "ANOMALY"
    with session_scope() as session:
        told = session.scalars(select(Notification).where(Notification.group_key == f"anomaly:{watch['id']}")).all()
        assert {str(n.user_id) for n in told} >= {manager_id}
        assert told[0].title.endswith("unusual spike")
        assert session.scalars(select(EmailMessage).where(EmailMessage.subject.like("Critical tickets per hour (probe)%"))).first()

    listed = client.get(f"{BASE}/anomalies?watch_id={watch['id']}&status=open&direction=up", headers=headers).get_json()
    assert listed["total"] >= 1
    one = listed["items"][0]
    assert one["series"] and one["granularity"] == "hour"
    assert client.get(f"{BASE}/anomalies/{one['id']}", headers=headers).get_json()["id"] == one["id"]
    seen = client.post(f"{BASE}/anomalies/{one['id']}/acknowledge", headers=headers).get_json()
    assert seen["status"] == "ACKNOWLEDGED"
    assert client.post(f"{BASE}/anomalies/{one['id']}/acknowledge", headers=headers).get_json()["status"] == "ACKNOWLEDGED"
    assert client.get(f"{BASE}/anomalies/{uuid4()}", headers=headers).status_code == 404
    assert client.post(f"{BASE}/anomalies/{uuid4()}/acknowledge", headers=headers).status_code == 404
    assert client.get(f"{BASE}/anomalies?page=x", headers=headers).status_code == 400

    everything = client.get(f"{BASE}/watches?q=probe", headers=headers).get_json()
    entry = next(item for item in everything["items"] if item["id"] == watch["id"])
    assert entry["sparkline"] and entry["last_anomaly_at"]
    assert client.get(f"{BASE}/watches?status=ANOMALY", headers=headers).status_code == 200
