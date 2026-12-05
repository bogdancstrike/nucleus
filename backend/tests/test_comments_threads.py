"""Comments on a record (§36), and the card's to-do list (§18): comments threads."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from tests.comments_support import COMMENTS, TASKS, _authenticate, task  # noqa: F401


@pytest.mark.database
def test_a_reply_cannot_land_on_a_different_record(client, monkeypatch, task):
    from src.core.data.db import session_scope
    from src.models.business import Ticket

    headers = _authenticate(monkeypatch)
    parent = client.post(
        COMMENTS,
        json={"resource_type": "task", "resource_id": task["id"], "body": "Parent."},
        headers=headers,
    ).get_json()

    with session_scope() as session:
        ticket = session.scalars(select(Ticket).where(Ticket.deleted_at.is_(None)).limit(1)).one()

    response = client.post(
        COMMENTS,
        json={
            "resource_type": "ticket",
            "resource_id": str(ticket.id),
            "parent_id": parent["id"],
            "body": "Answering something from another page.",
        },
        headers=headers,
    )

    assert response.status_code == 400


@pytest.mark.database
def test_a_mention_is_resolved_once_at_write_time(client, monkeypatch, task):
    headers = _authenticate(monkeypatch)

    comment = client.post(
        COMMENTS,
        json={
            "resource_type": "task",
            "resource_id": task["id"],
            "body": "@Mara Manager can you look at this?",
        },
        headers=headers,
    ).get_json()

    # Stored beside the body, so "what am I mentioned in?" is an indexed
    # question rather than a scan that re-parses every comment.
    assert len(comment["mentions"]) == 1


@pytest.mark.database
def test_a_deleted_comment_leaves_the_conversation(client, monkeypatch, task):
    headers = _authenticate(monkeypatch)
    comment = client.post(
        COMMENTS,
        json={"resource_type": "task", "resource_id": task["id"], "body": "Withdrawn."},
        headers=headers,
    ).get_json()

    assert client.delete(f"{COMMENTS}/{comment['id']}", headers=headers).status_code == 200

    thread = client.get(
        f"{COMMENTS}?resource_type=task&resource_id={task['id']}", headers=headers
    ).get_json()
    assert thread["items"] == []


@pytest.mark.database
def test_a_comment_on_a_dataset_that_does_not_exist_is_a_client_error(client, monkeypatch):
    response = client.get(
        f"{COMMENTS}?resource_type=secrets&resource_id={uuid4()}",
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400


@pytest.mark.database
def test_a_checklist_is_written_by_the_same_endpoint_as_everything_else(client, monkeypatch, task):
    headers = _authenticate(monkeypatch)

    body = client.put(
        f"{TASKS}/{task['id']}",
        json={"checklist": [{"text": "Draft the query", "done": True},
                            {"text": "Review it", "done": False}]},
        headers=headers,
    ).get_json()

    stored = next(field["value"] for field in body["fields"] if field["name"] == "checklist")
    # Ticking an item is an edit to the task, not a second kind of write with
    # a second set of rules — so it is audited like any other.
    assert stored == [{"text": "Draft the query", "done": True},
                      {"text": "Review it", "done": False}]


@pytest.mark.database
def test_a_checklist_item_needs_text(client, monkeypatch, task):
    response = client.put(
        f"{TASKS}/{task['id']}", json={"checklist": [{"done": True}]},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["field"] == "checklist"
