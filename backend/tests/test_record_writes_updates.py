"""Creating, editing and deleting a record (§9, §73): record writes updates."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.record_writes_support import TASKS, _authenticate, _field, scratch_task  # noqa: F401


def test_writing_a_record_needs_a_bearer_token(client):
    assert client.post(TASKS, json={"title": "x"}).status_code == 401
    assert client.put(f"{TASKS}/{uuid4()}", json={"status": "DONE"}).status_code == 401
    assert client.delete(f"{TASKS}/{uuid4()}").status_code == 401


@pytest.mark.database
def test_reading_a_record_does_not_carry_the_right_to_change_it(client, monkeypatch, scratch_task):
    # An analyst may read every record and write none of them, and is told
    # which permission is missing rather than which route to use (§76).
    _authenticate(monkeypatch, "analyst", "analyst")
    headers = {"Authorization": "Bearer writes-analyst"}

    assert client.get(f"{TASKS}/{scratch_task['id']}", headers=headers).status_code == 200
    refused = client.put(f"{TASKS}/{scratch_task['id']}", json={"status": "DONE"}, headers=headers)

    assert refused.status_code == 403
    assert refused.get_json()["details"]["missing"] == ["records.update"]


@pytest.mark.database
def test_editing_a_record_that_does_not_exist_is_a_404(client, monkeypatch):
    response = client.put(
        f"{TASKS}/{uuid4()}", json={"status": "DONE"}, headers=_authenticate(monkeypatch)
    )
    assert response.status_code == 404


@pytest.mark.database
def test_a_field_the_declaration_does_not_publish_cannot_be_written(client, monkeypatch, scratch_task):
    # Silently ignoring an unknown key is how a form that posts `assignee`
    # where the field is `assignee_id` appears to save and changes nothing.
    response = client.put(
        f"{TASKS}/{scratch_task['id']}",
        json={"reference": "TSK-00001", "board_position": 3},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["fields"] == ["board_position", "reference"]


@pytest.mark.database
def test_an_edit_moves_the_record_and_says_so(client, monkeypatch, scratch_task):
    response = client.put(
        f"{TASKS}/{scratch_task['id']}",
        json={"status": "IN_PROGRESS", "progress": 40},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "IN_PROGRESS"
    assert _field(body, "progress") == 40


@pytest.mark.database
def test_the_detail_publishes_which_fields_a_form_may_write(client, monkeypatch, scratch_task):
    from src.services.records.explorer import resources

    body = client.get(
        f"{TASKS}/{scratch_task['id']}", headers=_authenticate(monkeypatch)
    ).get_json()

    editable = {field["name"] for field in body["fields"] if field["editable"]}
    assert editable == {spec.name for spec in resources()["task"].editable}
    assert body["can_edit"] is True
    # The bounds a form enforces are the bounds the API enforces, because they
    # are the same declaration.
    progress = next(field for field in body["fields"] if field["name"] == "progress")
    assert (progress["minimum"], progress["maximum"]) == (0, 100)


@pytest.mark.database
def test_a_value_outside_the_declared_bounds_is_refused_with_the_bounds(client, monkeypatch, scratch_task):
    response = client.put(
        f"{TASKS}/{scratch_task['id']}", json={"progress": 400},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["maximum"] == 100


@pytest.mark.database
def test_a_status_outside_the_vocabulary_is_refused_and_the_vocabulary_named(client, monkeypatch, scratch_task):
    from src.core import vocabulary

    response = client.put(
        f"{TASKS}/{scratch_task['id']}", json={"status": "ALMOST_DONE"},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["allowed"] == list(vocabulary.TASK_STATUS)


@pytest.mark.database
def test_a_foreign_key_that_points_nowhere_is_a_client_error_not_a_500(client, monkeypatch, scratch_task):
    # Checked before the INSERT, against the table the column's own ForeignKey
    # names — so a dangling id is a 404 about the assignee rather than an
    # IntegrityError surfacing as a 500.
    response = client.put(
        f"{TASKS}/{scratch_task['id']}", json={"assignee_id": str(uuid4())},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 404
    assert response.get_json()["details"]["field"] == "assignee_id"
