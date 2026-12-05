"""The approvals inbox: one queue, pluggable kinds, decisions that do something: approvals request."""

from __future__ import annotations

import pytest

from tests.approvals_support import APPROVALS, PREFIX, _remove_access_membership, as_  # noqa: F401

pytestmark = pytest.mark.database


def test_an_access_request_once_approved_grants_the_permission(client, as_):
    asked = client.post(f"{APPROVALS}/access", json={"permission": "audit.view", "path": "/admin/audit",
                                                     "reason": "I review incidents"}, headers=as_("user"))
    assert asked.status_code == 201, asked.json
    body = asked.json
    assert body["kind"] == "access" and body["status"] == "PENDING" and body["mine"]
    assert body["can_decide"] is False

    again = client.post(f"{APPROVALS}/access", json={"permission": "audit.view"}, headers=as_("user"))
    assert again.json["already_pending"] is True and again.json["id"] == body["id"]

    # An administrator sees it in the inbox, with the badge counting it.
    inbox = client.get(APPROVALS, query_string={"scope": "inbox", "kind": "access"}, headers=as_("admin"))
    assert inbox.status_code == 200
    assert any(item["id"] == body["id"] and item["can_decide"] for item in inbox.json["items"])
    counts = client.get(f"{PREFIX}/notifications/counts", headers=as_("admin")).json
    assert counts["pending_approvals"] >= 1

    detail = client.get(f"{APPROVALS}/{body['id']}", headers=as_("admin")).json
    assert detail["details"]["facts"][1]["value"] == "audit.view"
    assert [event["action"] for event in detail["history"]] == ["SUBMITTED"]

    decided = client.post(f"{APPROVALS}/{body['id']}/decision",
                          json={"decision": "approve", "comment": "ok"}, headers=as_("admin"))
    assert decided.status_code == 200, decided.json
    assert decided.json["status"] == "APPROVED"
    assert [event["action"] for event in decided.json["history"]] == ["SUBMITTED", "APPROVED"]

    me = client.get(f"{PREFIX}/api/me", headers=as_("user")).json
    assert "audit.view" in me["permissions"]

    # Having it now, asking again is a conflict rather than a second request.
    assert client.post(f"{APPROVALS}/access", json={"permission": "audit.view"},
                       headers=as_("user")).status_code == 409

    # The requester was told, and the decision is in the history scope.
    notes = client.get(f"{PREFIX}/notifications", headers=as_("user")).json
    assert any("approved" in item["title"] for item in notes["items"])
    history = client.get(APPROVALS, query_string={"scope": "history"}, headers=as_("user")).json
    assert any(item["id"] == body["id"] for item in history["items"])

    _remove_access_membership("audit.view", "user")


def test_access_requests_refuse_what_is_not_a_permission(client, as_):
    response = client.post(f"{APPROVALS}/access", json={"permission": "nope.never"}, headers=as_("user"))
    assert response.status_code == 400


def test_nobody_decides_their_own_request_and_rejection_needs_a_reason(client, as_):
    asked = client.post(f"{APPROVALS}/access", json={"permission": "flags.manage"}, headers=as_("manager"))
    ident = asked.json["id"]
    # The manager cannot decide access at all; the admin can, but needs a reason to reject.
    assert client.post(f"{APPROVALS}/{ident}/decision", json={"decision": "approve"},
                       headers=as_("manager")).status_code == 403
    assert client.post(f"{APPROVALS}/{ident}/decision", json={"decision": "reject"},
                       headers=as_("admin")).status_code == 400
    assert client.post(f"{APPROVALS}/{ident}/decision", json={"decision": "maybe"},
                       headers=as_("admin")).status_code == 400
    rejected = client.post(f"{APPROVALS}/{ident}/decision",
                           json={"decision": "reject", "comment": "Not your area"}, headers=as_("admin"))
    assert rejected.json["status"] == "REJECTED"
    assert rejected.json["decision_comment"] == "Not your area"
    # Deciding twice is refused with the reason.
    assert client.post(f"{APPROVALS}/{ident}/decision", json={"decision": "approve"},
                       headers=as_("admin")).status_code == 400

    own = client.post(f"{APPROVALS}/access", json={"permission": "nope"}, headers=as_("admin"))
    assert own.status_code in (400, 409)


def test_a_request_is_invisible_to_people_who_neither_asked_nor_decide(client, as_):
    asked = client.post(f"{APPROVALS}/access", json={"permission": "logs.view"}, headers=as_("analyst"))
    assert client.get(f"{APPROVALS}/{asked.json['id']}", headers=as_("operator")).status_code == 404
    assert client.get(f"{APPROVALS}/{asked.json['id']}", headers=as_("analyst")).status_code == 200


def test_withdrawing_is_the_requesters_alone(client, as_):
    asked = client.post(f"{APPROVALS}/access", json={"permission": "api.manage"}, headers=as_("operator"))
    ident = asked.json["id"]
    assert client.post(f"{APPROVALS}/{ident}/withdraw", headers=as_("admin")).status_code == 404
    withdrawn = client.post(f"{APPROVALS}/{ident}/withdraw", headers=as_("operator"))
    assert withdrawn.json["status"] == "WITHDRAWN"
    assert client.post(f"{APPROVALS}/{ident}/withdraw", headers=as_("operator")).status_code == 400


def test_bulk_decisions_succeed_or_fail_one_at_a_time(client, as_):
    first = client.post(f"{APPROVALS}/access", json={"permission": "jobs.manage"}, headers=as_("analyst")).json
    second = client.post(f"{APPROVALS}/access", json={"permission": "flags.manage"}, headers=as_("analyst")).json
    own = client.post(f"{APPROVALS}/access", json={"permission": "integrations.manage"},
                      headers=as_("manager")).json
    result = client.post(f"{APPROVALS}/bulk", json={"decision": "reject", "comment": "Batch says no",
                                                    "ids": [first["id"], second["id"], own["id"],
                                                            "11111111-1111-1111-1111-111111111111"]},
                         headers=as_("admin"))
    assert result.status_code == 200
    assert result.json["decided"] == 3 and result.json["failed"] == 1
    assert client.post(f"{APPROVALS}/bulk", json={"decision": "approve", "ids": []},
                       headers=as_("admin")).status_code == 400
    assert client.post(f"{APPROVALS}/bulk", json={"decision": "x", "ids": ["a"]},
                       headers=as_("admin")).status_code == 400
    assert client.post(f"{APPROVALS}/bulk", json={"decision": "approve", "ids": ["a"] * 101},
                       headers=as_("admin")).status_code == 400
