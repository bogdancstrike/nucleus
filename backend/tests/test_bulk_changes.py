"""One gesture over many records (§43, §75): bulk changes."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.bulk_support import (  # noqa: F401
    BULK,
    PREVIEW,
    TASKS,
    _authenticate,
    scratch,
    untouched_dataset,
)


@pytest.mark.database
def test_a_change_the_form_would_refuse_is_refused_here_too(client, monkeypatch, scratch):
    """One validator, not two.

    A bulk edit that accepted a status the form refuses is how a value no
    screen can produce gets into the database — and `record_writes.coerce` is
    the function the form itself uses, so the two cannot drift.
    """
    for url in (PREVIEW, BULK):
        response = client.post(
            url,
            json={"action": "update", "changes": {"status": "NOT_A_STATUS"},
                  "ids": [scratch[0]["id"]]},
            headers=_authenticate(monkeypatch),
        )
        assert response.status_code == 400, url
        assert response.get_json()["details"]["field"] == "status"


@pytest.mark.database
def test_an_update_with_nothing_to_change_is_refused(client, monkeypatch, scratch):
    response = client.post(
        BULK,
        json={"action": "update", "changes": {}, "ids": [scratch[0]["id"]]},
        headers=_authenticate(monkeypatch),
    )
    assert response.status_code == 400
    assert "changes" in response.get_json()["details"]


@pytest.mark.database
def test_one_gesture_updates_every_selected_record_and_audits_each(
    client, monkeypatch, scratch
):
    """The audit rows are the point.

    Two hundred records changed by one gesture must leave the ledger saying
    what two hundred single edits would have said — including that a status
    change is a status change and not an edit, which is a decision
    `record_writes` owns and this path reuses rather than re-implements.
    """
    from src.core.data.db import session_scope
    from src.models.platform import AuditLog

    headers = _authenticate(monkeypatch)
    ids = [record["id"] for record in scratch]
    response = client.post(
        BULK,
        json={"action": "update", "changes": {"status": "IN_PROGRESS"}, "ids": ids},
        headers=headers,
    )
    assert response.status_code == 200
    body = response.get_json()
    assert (body["requested"], body["applied"], body["failed"]) == (3, 3, [])
    assert body["message"] == "Updated 3 tasks."

    # Read back from the server rather than trusted from the answer.
    for record_id in ids:
        row = client.get(f"{TASKS}/{record_id}", headers=headers).get_json()
        assert next(f["value"] for f in row["fields"] if f["name"] == "status") == "IN_PROGRESS"

    with session_scope() as session:
        actions = session.scalars(
            select(AuditLog.action).where(AuditLog.resource_id.in_([str(i) for i in ids]))
        ).all()
    # One per record, and a move rather than an edit.
    assert actions.count("STATUS_CHANGE") == 3


@pytest.mark.database
def test_a_row_that_already_had_the_value_is_neither_applied_nor_failed(
    client, monkeypatch, scratch
):
    headers = _authenticate(monkeypatch)
    ids = [record["id"] for record in scratch]
    client.post(
        BULK,
        json={"action": "update", "changes": {"status": "DONE"}, "ids": ids[:1]},
        headers=headers,
    )

    again = client.post(
        BULK, json={"action": "update", "changes": {"status": "DONE"}, "ids": ids},
        headers=headers,
    ).get_json()
    # Folding a no-op into "applied" reports work that did not happen; folding
    # it into "failed" reports a problem that is not one.
    assert (again["applied"], again["unchanged"], again["failed"]) == (2, 1, [])
    assert again["message"] == "Updated 2 tasks; 1 already had those values."
