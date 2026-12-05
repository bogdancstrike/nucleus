"""Record version history with point-in-time restore (§17) — record versions."""

from __future__ import annotations

from datetime import timedelta
from uuid import uuid4

import pytest

from src.core.utils.clock import now
from tests.record_versions_support import TASKS, _auth, _versions, headers, task  # noqa: F401

pytestmark = pytest.mark.database


def test_versions_need_a_token(client):
    assert client.get(f"{TASKS}/{uuid4()}/versions").status_code == 401


def test_each_write_is_a_full_version(client, headers, task):
    body = _versions(client, headers, task)
    versions = body["versions"]
    assert [v["action"] for v in versions] == ["CREATE", "UPDATE", "UPDATE"]
    assert [v["number"] for v in versions] == [1, 2, 3]
    assert body["current"] == 3
    first, second, third = (v["state"] for v in versions)
    assert (first["title"], first["priority"], first["progress"]) == ("Version probe", "LOW", 10)
    assert (second["title"], second["priority"]) == ("Version probe", "HIGH")
    assert (third["title"], third["progress"]) == ("Version probe, renamed", 60)
    assert versions[2]["changed"] == ["progress", "title"]
    assert versions[0]["actor"] == "Ada Administrator"
    assert body["can_restore"] is True
    assert any(field["name"] == "priority" for field in body["fields"])


def test_as_of_picks_the_version_in_force(client, headers, task):
    body = _versions(client, headers, task)
    from urllib.parse import quote

    second_at = body["versions"][1]["at"]
    assert _versions(client, headers, task, f"?at={quote(second_at)}")["as_of"] == 2
    tomorrow = (now() + timedelta(days=1)).date().isoformat()
    assert _versions(client, headers, task, f"?at={tomorrow}")["as_of"] == 3
    early = client.get(f"{TASKS}/{task}/versions?at=2001-01-01", headers=headers)
    assert early.status_code == 404
    assert client.get(f"{TASKS}/{task}/versions?at=whenever", headers=headers).status_code == 400


def test_two_versions_compare_side_by_side(client, headers, task):
    body = client.get(f"{TASKS}/{task}/versions/compare?a=1&b=3", headers=headers).get_json()
    assert body["a"]["number"] == 1 and body["b"]["number"] == 3
    differing = {row["name"] for row in body["fields"] if row["differs"]}
    assert differing == {"title", "priority", "progress"}
    assert body["differences"] == 3
    default = client.get(f"{TASKS}/{task}/versions/compare", headers=headers).get_json()
    assert (default["a"]["number"], default["b"]["number"]) == (2, 3)
    assert client.get(f"{TASKS}/{task}/versions/compare?a=9", headers=headers).status_code == 404
    assert client.get(f"{TASKS}/{task}/versions/compare?a=x", headers=headers).status_code == 400


def test_restore_one_field_is_audited_and_becomes_a_version(client, headers, task):
    body = _versions(client, headers, task)
    restored = client.post(f"{TASKS}/{task}/versions/restore", json={
        "version": 1, "fields": ["priority"], "expected_updated_at": body["updated_at"],
    }, headers=headers)
    assert restored.status_code == 200, restored.get_json()
    result = restored.get_json()
    assert result["restored"] == ["priority"]
    assert result["message"] == "Restored 1 field from version 1."
    latest = result["history"]["versions"][-1]
    assert latest["action"] == "RESTORE"
    assert latest["restored_from"] == 1
    assert latest["state"]["priority"] == "LOW"
    assert latest["state"]["title"] == "Version probe, renamed"
    record = client.get(f"{TASKS}/{task}", headers=headers).get_json()
    assert next(f for f in record["fields"] if f["name"] == "priority")["value"] == "LOW"

    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.platform import AuditLog

    with session_scope() as session:
        row = session.scalars(select(AuditLog).where(AuditLog.resource_id == task, AuditLog.action == "RESTORE")).one()
        assert row.metadata_json["restored_version"] == 1
        assert row.metadata_json["fields"] == ["priority"]
        assert row.changes == {"priority": {"from": "HIGH", "to": "LOW"}}


def test_restore_a_whole_version_and_undo_it(client, headers, task):
    whole = client.post(f"{TASKS}/{task}/versions/restore", json={"version": 1}, headers=headers).get_json()
    assert set(whole["restored"]) == {"title", "priority", "progress"}
    current = whole["history"]["versions"][-1]["state"]
    assert current["title"] == "Version probe"
    # The restore is itself a version, so it can be undone.
    undo = client.post(f"{TASKS}/{task}/versions/restore", json={"version": 3}, headers=headers).get_json()
    assert undo["history"]["versions"][-1]["state"]["title"] == "Version probe, renamed"
    same = client.post(f"{TASKS}/{task}/versions/restore", json={"version": 3}, headers=headers).get_json()
    assert same["restored"] == []
    assert same["message"].startswith("Nothing to restore")


@pytest.mark.parametrize("payload,status", [
    ({}, 400),
    ({"version": "x"}, 400),
    ({"version": 99}, 404),
    ({"version": 1, "fields": []}, 400),
    ({"version": 1, "fields": ["colour"]}, 400),
    ({"version": 1, "expected_updated_at": "2001-01-01T00:00:00Z"}, 409),
    ({"version": 1, "expected_updated_at": "never"}, 400),
])
def test_restore_refuses_what_it_cannot_do(client, headers, task, payload, status):
    response = client.post(f"{TASKS}/{task}/versions/restore", json=payload, headers=headers)
    assert response.status_code == status, response.get_json()


def test_restore_needs_the_permission(client, monkeypatch, task):
    analyst = _auth(monkeypatch, "analyst", "analyst")
    assert client.get(f"{TASKS}/{task}/versions", headers=analyst).get_json()["can_restore"] is False
    refused = client.post(f"{TASKS}/{task}/versions/restore", json={"version": 1}, headers=analyst)
    assert refused.status_code == 403
    assert client.post(f"{TASKS}/{task}/versions/restore", json=[1], headers=analyst).status_code == 400
