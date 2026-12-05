"""Creating, editing and deleting a record (§9, §73): record writes creation."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from tests.record_writes_support import PREFIX, TASKS, _authenticate, _field, scratch_task  # noqa: F401


@pytest.mark.database
def test_a_real_assignee_is_accepted(client, monkeypatch, scratch_task):
    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        user = session.scalars(select(User).where(User.deleted_at.is_(None)).limit(1)).one()

    body = client.put(
        f"{TASKS}/{scratch_task['id']}", json={"assignee_id": str(user.id)},
        headers=_authenticate(monkeypatch),
    ).get_json()

    assert _field(body, "assignee_id") == str(user.id)


@pytest.mark.database
def test_a_created_record_is_named_by_the_server_in_the_seeded_shape(scratch_task):
    # `TSK-00042`, like every other task — a dataset that visibly splits into
    # "the seeded ones" and "the ones somebody made" is not a demo.
    assert scratch_task["subtitle"].startswith("TSK-")
    assert len(scratch_task["subtitle"]) == len("TSK-00001")


@pytest.mark.database
def test_a_client_cannot_choose_the_identifier(client, monkeypatch):
    response = client.post(
        TASKS, json={"title": "Mine", "reference": "TSK-00001"},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["fields"] == ["reference"]


@pytest.mark.database
def test_creating_without_a_required_field_says_which_one(client, monkeypatch):
    response = client.post(TASKS, json={"status": "NEW"}, headers=_authenticate(monkeypatch))

    assert response.status_code == 400
    assert response.get_json()["details"]["field"] == "title"


@pytest.mark.database
def test_creating_needs_its_own_permission(client, monkeypatch):
    _authenticate(monkeypatch, "analyst", "analyst")
    response = client.post(
        TASKS, json={"title": "Not mine"}, headers={"Authorization": "Bearer writes-analyst"}
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["records.create"]


@pytest.mark.database
def test_an_edit_written_against_a_stale_version_is_refused(client, monkeypatch, scratch_task):
    headers = _authenticate(monkeypatch)
    stale = (datetime.now(UTC) - timedelta(hours=1)).isoformat()

    response = client.put(
        f"{TASKS}/{scratch_task['id']}",
        json={"status": "DONE", "expected_updated_at": stale},
        headers=headers,
    )

    assert response.status_code == 409
    assert response.get_json()["details"]["expected"].startswith(stale[:16])
    # And the version it was actually written against goes through.
    fresh = client.get(f"{TASKS}/{scratch_task['id']}", headers=headers).get_json()
    accepted = client.put(
        f"{TASKS}/{scratch_task['id']}",
        json={"status": "DONE", "expected_updated_at": fresh["updated_at"]},
        headers=headers,
    )
    assert accepted.status_code == 200


@pytest.mark.database
def test_a_deleted_record_is_gone_from_the_list_and_from_its_own_address(client, monkeypatch, scratch_task):
    headers = _authenticate(monkeypatch)

    assert client.delete(f"{TASKS}/{scratch_task['id']}", headers=headers).status_code == 200
    assert client.get(f"{TASKS}/{scratch_task['id']}", headers=headers).status_code == 404

    listed = client.post(
        f"{PREFIX}/api/explorer/query",
        json={"resource_type": "task", "filters": {"title": "Scratch task"}},
        headers=headers,
    ).get_json()
    assert all(item["id"] != scratch_task["id"] for item in listed["items"])


@pytest.mark.database
def test_deleting_needs_its_own_permission(client, monkeypatch, scratch_task):
    _authenticate(monkeypatch, "operator", "operator")
    response = client.delete(
        f"{TASKS}/{scratch_task['id']}", headers={"Authorization": "Bearer writes-operator"}
    )

    # An operator works the queue and may edit a record; removing one is a
    # different act and a different permission.
    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["records.delete"]
