"""Audit explorer HTTP contract (§21): audit ledger filters."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.audit_support import PREFIX, _authenticate, _plant, planted  # noqa: F401


def test_the_ledger_requires_a_bearer_token(client):
    assert client.get(f"{PREFIX}/admin/audit").status_code == 401
    assert client.get(f"{PREFIX}/admin/audit/catalog").status_code == 401
    assert client.get(f"{PREFIX}/admin/audit/{uuid4()}").status_code == 401
    assert client.get(f"{PREFIX}/api/audit/timeline").status_code == 401


@pytest.mark.database
def test_a_role_without_audit_view_is_refused_and_told_which_permission(client, monkeypatch):
    # OPERATOR reads records but not the ledger, which is the distinction the
    # whole screen depends on.
    headers = _authenticate(monkeypatch, "operator", "operator")

    response = client.get(f"{PREFIX}/admin/audit", headers=headers)

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["audit.view"]


@pytest.mark.database
def test_the_catalogue_publishes_the_vocabulary_the_filters_are_built_from(client, monkeypatch):
    body = client.get(
        f"{PREFIX}/admin/audit/catalog", headers=_authenticate(monkeypatch)
    ).get_json()

    names = {field["name"] for field in body["fields"]}
    assert {"action", "actor_label", "resource_type", "result", "correlation_id"} <= names
    assert "CREATE" in body["actions"]
    assert "DENIED" in body["results"]
    assert body["total"] > 0

    # The builder can never offer an operator the backend would reject,
    # because both read this one declaration.
    action = next(field for field in body["fields"] if field["name"] == "action")
    assert set(action["operators"]) >= {"eq", "in", "not_in"}
    assert "contains" not in action["operators"]


@pytest.mark.database
def test_the_ledger_pages_and_facets_in_sql(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/admin/audit?page_size=10", headers=headers).get_json()

    assert len(body["items"]) == 10
    assert body["total"] > 10
    assert body["page_size"] == 10
    # Facets are computed over the whole filtered result, not the ten rows.
    assert sum(entry["count"] for entry in body["facets"]["action"]) > 10
    assert body["items"][0]["occurred_at"] >= body["items"][-1]["occurred_at"]


@pytest.mark.database
def test_filters_narrow_the_ledger_rather_than_the_page(client, monkeypatch, planted):
    _plant(planted, action="EXPORT", result="DENIED", actor_label="Audit Test Denied")
    headers = _authenticate(monkeypatch)

    denied = client.get(
        f"{PREFIX}/admin/audit?action=EXPORT&result=DENIED&page_size=100", headers=headers
    ).get_json()

    assert denied["total"] >= 1
    assert {item["action"] for item in denied["items"]} == {"EXPORT"}
    assert {item["result"] for item in denied["items"]} == {"DENIED"}


@pytest.mark.database
def test_an_investigation_starts_from_a_correlation_id(client, monkeypatch, planted):
    # The id on a failed request's error message has to lead somewhere, or it
    # is decoration.
    correlation = uuid4().hex
    _plant(planted, correlation_id=correlation)
    headers = _authenticate(monkeypatch)

    found = client.get(
        f"{PREFIX}/admin/audit?correlation_id={correlation}", headers=headers
    ).get_json()

    assert found["total"] == 1
    assert found["items"][0]["correlation_id"] == correlation


@pytest.mark.database
def test_an_entry_distinguishes_added_changed_and_cleared_fields(client, monkeypatch, planted):
    identifier = _plant(
        planted,
        before={"status": "OPEN", "assignee": "Ana Pop", "note": None},
        after={"status": "CLOSED", "assignee": None, "note": "resolved on call"},
    )
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/admin/audit/{identifier}", headers=headers).get_json()

    kinds = {change["field"]: change["kind"] for change in body["changes"]}
    assert kinds == {"status": "changed", "assignee": "cleared", "note": "added"}
    status = next(change for change in body["changes"] if change["field"] == "status")
    assert (status["from"], status["to"]) == ("OPEN", "CLOSED")
    assert body["changed_fields"] == ["assignee", "note", "status"]
