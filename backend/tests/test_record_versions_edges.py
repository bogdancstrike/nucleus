"""Record version history with point-in-time restore (§17): record versions edges."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.services.records import versions as service
from tests.record_versions_support import PREFIX, TASKS, _auth, _versions, headers, task  # noqa: F401

pytestmark = pytest.mark.database


def test_a_reference_that_no_longer_exists_cannot_be_restored(client, headers, task):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.platform import AuditLog

    with session_scope() as session:
        create = session.scalars(select(AuditLog).where(AuditLog.resource_id == task,
                                                        AuditLog.action == "CREATE")).one()
        create.state_after = {**create.state_after, "assignee_id": str(uuid4())}
        create.changes = {**(create.changes or {}), "assignee_id": {"from": None, "to": create.state_after["assignee_id"]}}
    response = client.post(f"{TASKS}/{task}/versions/restore", json={"version": 1, "fields": ["assignee_id"]},
                           headers=headers)
    assert response.status_code == 400
    assert "cannot be restored" in response.get_json()["message"]


def test_a_record_older_than_its_trail_starts_with_the_earliest_recorded(client, headers):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.business import Task

    made = client.post(TASKS, json={"title": "Baseline probe", "priority": "LOW"}, headers=headers).get_json()
    client.put(f"{TASKS}/{made['id']}", json={"priority": "CRITICAL"}, headers=headers)
    from src.models.platform import AuditLog

    with session_scope() as session:
        session.query(AuditLog).filter(AuditLog.resource_id == made["id"], AuditLog.action == "CREATE").delete()
        assert session.scalars(select(Task).where(Task.id == made["id"])).first()
    body = _versions(client, headers, made["id"])
    assert body["versions"][0]["action"] == "BASELINE"
    assert body["versions"][0]["state"]["priority"] == "LOW"
    assert body["versions"][1]["state"]["priority"] == "CRITICAL"


def test_references_are_named(client, headers):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        manager = session.scalars(select(User).where(User.username == "manager")).first()
        manager_id, manager_name = str(manager.id), manager.full_name
    made = client.post(TASKS, json={"title": "Reference probe"}, headers=headers).get_json()
    client.put(f"{TASKS}/{made['id']}", json={"assignee_id": manager_id}, headers=headers)
    body = _versions(client, headers, made["id"])
    assert body["references"]["user"][manager_id] == manager_name


def test_contracts_have_versions_too(client, headers, monkeypatch):
    customer = client.post(f"{PREFIX}/api/explorer/query", json={
        "resource_type": "customer", "columns": ["name"], "page_size": 1}, headers=headers).get_json()["items"][0]
    made = client.post(f"{PREFIX}/api/contracts", json={
        "title": "Versioned contract", "customer_id": customer["id"], "value": 100,
        "start_date": "2026-01-01", "end_date": "2027-01-01",
    }, headers=headers).get_json()
    client.put(f"{PREFIX}/api/contracts/{made['id']}", json={"value": 250, "notes": "Upsell"}, headers=headers)
    base = f"{PREFIX}/api/records/contract/{made['id']}/versions"
    body = client.get(base, headers=headers).get_json()
    assert [v["state"]["value"] for v in body["versions"]] == [100.0, 250.0]
    assert body["references"]["customer"][customer["id"]] == customer["name"]
    restored = client.post(f"{base}/restore", json={"version": 1, "fields": ["value"]}, headers=headers).get_json()
    assert restored["restored"] == ["value"]
    assert restored["history"]["versions"][-1]["state"]["value"] == 100.0
    assert restored["history"]["versions"][-1]["state"]["notes"] == "Upsell"
    viewer = _auth(monkeypatch, "user", "viewer")
    assert client.post(f"{base}/restore", json={"version": 1}, headers=viewer).status_code == 403


def test_unknown_datasets_and_records(client, headers):
    assert client.get(f"{PREFIX}/api/records/planet/{uuid4()}/versions", headers=headers).status_code == 400
    assert client.get(f"{TASKS}/{uuid4()}/versions", headers=headers).status_code == 404
    assert client.get(f"{PREFIX}/api/records/contract/{uuid4()}/versions", headers=headers).status_code == 404


def test_touched_falls_back_to_the_states_when_there_is_no_diff():
    class Row:
        changes = None
        state_before = {"title": "a", "other": 1}
        state_after = None
        action = "UPDATE"

    assert service._touched(Row(), {"title": {}}) == {"title": "a"}

    class Bare(Row):
        state_before = None
        state_after = {"title": "b"}

    assert service._touched(Bare(), {"title": {}}) == {"title": None}
