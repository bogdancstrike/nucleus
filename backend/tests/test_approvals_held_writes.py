"""The approvals inbox: one queue, pluggable kinds, decisions that do something: approvals held writes."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from tests.approvals_support import APPROVALS, PREFIX, _priority_rule, _ticket_id, _value, as_  # noqa: F401

pytestmark = pytest.mark.database


def test_publishing_a_report_needs_approval_and_then_happens(client, as_):
    from src.models.identity import User
    from src.models.personal import Report

    with session_scope() as session:
        owner = session.scalars(select(User).where(User.username == "analyst")).first()
        report = Report(name="Churn by segment (test)", owner_id=owner.id, scope="PRIVATE",
                        resource_type="customer")
        session.add(report)
        session.flush()
        report_id = str(report.id)

    assert client.post(f"{APPROVALS}/report-publish", json={"report_id": report_id},
                       headers=as_("operator")).status_code == 404
    asked = client.post(f"{APPROVALS}/report-publish", json={"report_id": report_id},
                        headers=as_("analyst"))
    assert asked.status_code == 201
    assert client.post(f"{APPROVALS}/report-publish", json={"report_id": report_id},
                       headers=as_("analyst")).json["already_pending"] is True
    detail = client.get(f"{APPROVALS}/{asked.json['id']}", headers=as_("manager")).json
    assert detail["details"]["facts"][0]["value"] == "Private"
    client.post(f"{APPROVALS}/{asked.json['id']}/decision", json={"decision": "approve"}, headers=as_("manager"))
    with session_scope() as session:
        assert session.get(Report, report_id).scope == "ORGANIZATION"
    assert client.post(f"{APPROVALS}/report-publish", json={"report_id": report_id},
                       headers=as_("analyst")).status_code == 409


def test_an_unknown_kind_is_a_clear_error():
    from src.core.http.errors import ValidationError
    from src.services.decisions import approvals

    with pytest.raises(ValidationError):
        approvals.provider_for("nonsense")


def test_a_rule_holds_a_grid_save_and_a_selection_edit_too(client, as_, app):
    """The bulk paths used to write straight past the rule a form save obeys."""
    import dataclasses

    from src.services.records.bulk import bulk_apply
    from tests.personas import principal

    _priority_rule(client, as_)
    ticket_id = _ticket_id()
    record = f"{PREFIX}/api/records/ticket/{ticket_id}"
    original = _value(client.get(record, headers=as_("operator")).json, "priority")

    grid = client.post(f"{PREFIX}/api/records/ticket/bulk", json={
        "rows": [{"id": ticket_id, "changes": {"priority": "CRITICAL"}}]}, headers=as_("operator"))
    assert grid.status_code == 200, grid.json
    assert grid.json["held"] == 1 and grid.json["applied"] == 0
    assert grid.json["results"][0]["status"] == "held"
    assert _value(client.get(record, headers=as_("operator")).json, "priority") == original

    # A selection edit needs `records.bulk`, which an operator does not hold...
    refused = client.post(f"{PREFIX}/api/records/ticket/bulk", json={
        "ids": [ticket_id], "action": "update", "changes": {"priority": "CRITICAL"}}, headers=as_("operator"))
    assert refused.status_code == 403
    # ...and somebody who holds it but cannot approve is held as well.
    bulk_operator = principal(app, "operator")
    bulk_operator = dataclasses.replace(bulk_operator, permissions=bulk_operator.permissions | {"records.bulk"})
    with session_scope() as session:
        answer = bulk_apply.apply(session, "ticket", {
            "ids": [ticket_id], "action": "update", "changes": {"priority": "CRITICAL"}},
            principal=bulk_operator)
    assert answer["applied"] == 0 and len(answer["held"]) == 1
    assert _value(client.get(record, headers=as_("operator")).json, "priority") == original


def test_a_rule_holds_a_version_restore(client, as_):
    _priority_rule(client, as_)
    ticket_id = _ticket_id()
    record = f"{PREFIX}/api/records/ticket/{ticket_id}"
    original = _value(client.get(record, headers=as_("admin")).json, "priority")
    # An approver's own edits are not held: make a CRITICAL version, then undo it.
    assert client.put(record, json={"priority": "CRITICAL"}, headers=as_("admin")).status_code == 200
    assert client.put(record, json={"priority": original}, headers=as_("admin")).status_code == 200

    versions = client.get(f"{record}/versions", headers=as_("operator")).json
    critical = [v for v in versions["versions"] if v["state"].get("priority") == "CRITICAL"]
    assert critical, versions
    restored = client.post(f"{record}/versions/restore", json={
        "version": critical[-1]["number"], "fields": ["priority"]}, headers=as_("operator"))
    assert restored.status_code == 200, restored.json
    assert restored.json["restored"] == [] and restored.json["pending_approval"]["kind"] == "change"
    assert _value(client.get(record, headers=as_("operator")).json, "priority") == original
