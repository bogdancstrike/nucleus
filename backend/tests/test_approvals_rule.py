"""The approvals inbox: one queue, pluggable kinds, decisions that do something: approvals rule."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from tests.approvals_support import APPROVALS, PREFIX, _ticket_id, _value, as_  # noqa: F401

pytestmark = pytest.mark.database


def test_the_listing_filters_by_kind_requester_age_and_text(client, as_):
    client.post(f"{APPROVALS}/access", json={"permission": "logs.view"}, headers=as_("user"))
    from src.models.identity import User

    with session_scope() as session:
        user_id = str(session.scalars(select(User.id).where(User.username == "user")).first())
    for age in ("today", "week", "older", "overdue"):
        response = client.get(APPROVALS, query_string={"scope": "all", "age": age}, headers=as_("admin"))
        assert response.status_code == 200, (age, response.json)
    narrowed = client.get(APPROVALS, query_string={"scope": "all", "requester_id": user_id, "q": "logs",
                                                   "kind": "access", "status": "pending",
                                                   "sort": "due_at", "order": "asc"},
                          headers=as_("admin")).json
    assert narrowed["total"] >= 1
    assert all(item["requester"]["id"] == user_id for item in narrowed["items"])
    assert {kind["kind"] for kind in narrowed["kinds"]} >= {"access", "change", "report", "timesheet"}
    assert narrowed["facets"]["kind"].get("access", 0) >= 1
    mine = client.get(APPROVALS, query_string={"scope": "mine"}, headers=as_("user")).json
    assert mine["counts"]["mine_pending"] >= 1
    assert client.get(APPROVALS, query_string={"scope": "nope"}, headers=as_("admin")).status_code == 400
    assert client.get(APPROVALS, query_string={"age": "ancient"}, headers=as_("admin")).status_code == 400
    assert client.get(APPROVALS, query_string={"sort": "title"}, headers=as_("admin")).status_code == 400
    # A viewer decides nothing, so their inbox is empty whatever exists.
    assert client.get(APPROVALS, headers=as_("user")).json["total"] == 0


def test_a_rule_holds_an_edit_back_until_it_is_approved(client, as_):
    rules = client.get(f"{APPROVALS}/rules", headers=as_("operator")).json
    assert rules["can_manage"] is False
    assert any(entry["resource_type"] == "ticket" for entry in rules["catalogue"])
    assert client.post(f"{APPROVALS}/rules", json={"name": "x"}, headers=as_("operator")).status_code == 403

    made = client.post(f"{APPROVALS}/rules", json={
        "name": "Critical needs a lead", "resource_type": "ticket", "field": "priority",
        "operator": "EQUALS", "value": "CRITICAL"}, headers=as_("manager"))
    assert made.status_code == 201, made.json
    rule_id = made.json["id"]

    ticket_id = _ticket_id()
    record = f"{PREFIX}/api/records/ticket/{ticket_id}"
    before = client.get(record, headers=as_("operator")).json
    original = _value(before, "priority")
    severity = _value(before, "severity")
    held = client.put(record, json={"priority": "CRITICAL"}, headers=as_("operator"))
    assert held.status_code == 200, held.json
    assert held.json["pending_approval"]["kind"] == "change"
    after = client.get(record, headers=as_("operator")).json
    assert _value(after, "priority") == original

    request_id = held.json["pending_approval"]["id"]
    detail = client.get(f"{APPROVALS}/{request_id}", headers=as_("manager")).json
    assert detail["details"]["changes"][0]["field"] == "priority"
    assert detail["details"]["changes"][0]["after"] == "CRITICAL"

    # Not a change the rule names: goes straight through.
    passed = client.put(record, json={"severity": "MAJOR"}, headers=as_("operator"))
    assert "pending_approval" not in passed.json

    approved = client.post(f"{APPROVALS}/{request_id}/decision", json={"decision": "approve"},
                           headers=as_("manager"))
    assert approved.status_code == 200, approved.json
    applied = client.get(record, headers=as_("operator")).json
    assert _value(applied, "priority") == "CRITICAL"
    # Leave the seeded ticket as it was found.
    client.put(record, json={"priority": original, "severity": severity}, headers=as_("manager"))

    edited = client.put(f"{APPROVALS}/rules/{rule_id}", json={"operator": "IN", "value": ["HIGH"]},
                        headers=as_("manager"))
    assert edited.json["operator"] == "IN"
    assert client.delete(f"{APPROVALS}/rules/{rule_id}", headers=as_("manager")).json["removed"] is True
    assert client.delete(f"{APPROVALS}/rules/{rule_id}", headers=as_("manager")).status_code == 404


@pytest.mark.parametrize("payload", [
    {"name": "", "resource_type": "ticket", "field": "priority"},
    {"name": "a", "resource_type": "nothing", "field": "priority"},
    {"name": "a", "resource_type": "ticket", "field": "reference"},
    {"name": "a", "resource_type": "ticket", "field": "priority", "operator": "LIKE"},
    {"name": "a", "resource_type": "order", "field": "total", "operator": "GT", "value": "lots"},
    {"name": "a", "resource_type": "ticket", "field": "priority", "operator": "IN", "value": "HIGH"},
])
def test_a_rule_that_cannot_work_is_refused(client, as_, payload):
    assert client.post(f"{APPROVALS}/rules", json=payload, headers=as_("manager")).status_code == 400


def test_rule_matching_covers_every_operator():
    from src.models.decisions.approvals import ChangeRule
    from src.services.decisions.approval_kinds import _matches

    assert _matches(ChangeRule(operator="ANY"), 1, 2)
    assert not _matches(ChangeRule(operator="ANY"), 2, 2)
    assert _matches(ChangeRule(operator="GT", value=100), 10, 500)
    assert not _matches(ChangeRule(operator="LT", value=100), 10, 500)
    assert not _matches(ChangeRule(operator="GT", value=100), 10, "x")
    assert _matches(ChangeRule(operator="IN", value=["A", "B"]), "C", "A")
