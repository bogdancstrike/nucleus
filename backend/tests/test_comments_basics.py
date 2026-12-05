"""Comments on a record (§36), and the card's to-do list (§18): comments basics."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.comments_support import COMMENTS, _authenticate, task  # noqa: F401


def test_comments_need_a_bearer_token(client):
    assert client.get(f"{COMMENTS}?resource_type=task&resource_id={uuid4()}").status_code == 401
    assert client.post(COMMENTS, json={"body": "hello"}).status_code == 401


@pytest.mark.database
def test_a_comment_joins_the_record_it_was_made_on(client, monkeypatch, task):
    headers = _authenticate(monkeypatch)

    posted = client.post(
        COMMENTS,
        json={"resource_type": "task", "resource_id": task["id"], "body": "Blocked on the API key."},
        headers=headers,
    )
    assert posted.status_code == 201

    thread = client.get(
        f"{COMMENTS}?resource_type=task&resource_id={task['id']}", headers=headers
    ).get_json()

    assert [item["body"] for item in thread["items"]] == ["Blocked on the API key."]
    assert thread["items"][0]["author"]["name"] == "Ada Administrator"
    assert thread["can_comment"] is True


@pytest.mark.database
def test_an_empty_comment_is_refused(client, monkeypatch, task):
    response = client.post(
        COMMENTS,
        json={"resource_type": "task", "resource_id": task["id"], "body": "   "},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["field"] == "body"


@pytest.mark.database
def test_reading_a_record_does_not_carry_the_right_to_annotate_it(client, monkeypatch, task):
    # An analyst reads everything and writes nothing — including comments.
    _authenticate(monkeypatch, "analyst", "analyst")
    headers = {"Authorization": "Bearer comments-analyst"}

    thread = client.get(
        f"{COMMENTS}?resource_type=task&resource_id={task['id']}", headers=headers
    )
    refused = client.post(
        COMMENTS,
        json={"resource_type": "task", "resource_id": task["id"], "body": "May I?"},
        headers=headers,
    )

    assert thread.status_code == 200
    # And the page is told before somebody types, not after (§76).
    assert thread.get_json()["can_comment"] is False
    assert refused.status_code == 403
    assert refused.get_json()["details"]["missing"] == ["records.comment"]


@pytest.mark.database
def test_only_the_author_may_change_what_was_said(client, monkeypatch, task):
    admin = _authenticate(monkeypatch)
    comment = client.post(
        COMMENTS,
        json={"resource_type": "task", "resource_id": task["id"], "body": "Mine."},
        headers=admin,
    ).get_json()

    _authenticate(monkeypatch, "manager", "manager")
    other = {"Authorization": "Bearer comments-manager"}

    assert client.put(f"{COMMENTS}/{comment['id']}", json={"body": "Not yours"},
                      headers=other).status_code == 403
    assert client.delete(f"{COMMENTS}/{comment['id']}", headers=other).status_code == 403


@pytest.mark.database
def test_an_edited_comment_says_that_it_was_edited(client, monkeypatch, task):
    headers = _authenticate(monkeypatch)
    comment = client.post(
        COMMENTS,
        json={"resource_type": "task", "resource_id": task["id"], "body": "First thought."},
        headers=headers,
    ).get_json()
    assert comment["edited_at"] is None

    edited = client.put(
        f"{COMMENTS}/{comment['id']}", json={"body": "Second thought."}, headers=headers
    ).get_json()

    # A comment that can be rewritten with no trace is not a record of a
    # conversation.
    assert edited["body"] == "Second thought."
    assert edited["edited_at"] is not None
