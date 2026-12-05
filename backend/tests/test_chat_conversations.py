"""Team chat (§47): channels, direct messages, unread, search, reactions, presence: chat conversations."""

from __future__ import annotations

import pytest

from tests.chat_support import (  # noqa: F401
    CHANNELS,
    COMMENTS,
    PREFIX,
    _name,
    _post,
    _user_id,
    live_calls,
    people,
)


@pytest.mark.database
def test_read_receipts_name_who_has_seen_the_conversation(client, people, live_calls):
    channel = client.post(CHANNELS, json={"name": _name(), "member_ids": [str(_user_id("manager"))]},
                          headers=people["admin"]).get_json()
    _post(client, people["admin"], channel["id"], "Read me")
    client.post(f"{COMMENTS}/read", json={"resource_type": "chat_channel", "resource_id": channel["id"]},
                headers=people["manager"])

    thread = client.get(f"{COMMENTS}?resource_type=chat_channel&resource_id={channel['id']}",
                        headers=people["admin"]).get_json()
    assert [item["name"] for item in thread["reads"]] == ["Mara Manager"]
    assert thread["my_last_read_at"] is not None
    assert any(call[1]["type"] == "thread.read" for call in live_calls)


@pytest.mark.database
def test_typing_is_said_to_the_others_and_never_stored(client, people, live_calls):
    channel = client.post(CHANNELS, json={"name": _name(), "member_ids": [str(_user_id("manager"))]},
                          headers=people["admin"]).get_json()
    live_calls.clear()
    response = client.post(f"{COMMENTS}/typing",
                           json={"resource_type": "chat_channel", "resource_id": channel["id"]},
                           headers=people["admin"])
    assert response.status_code == 200
    assert [call[0] for call in live_calls] == [str(_user_id("manager"))]
    assert live_calls[0][1]["user"]["name"] == "Ada Administrator"


@pytest.mark.database
def test_a_record_thread_is_announced_to_everybody_as_a_hint(client, people, live_calls):
    """A record's conversation has no member list; the hint carries only ids."""
    created = client.post(f"{PREFIX}/api/records/task", json={"title": "Chat hint fixture"},
                          headers=people["admin"]).get_json()
    try:
        live_calls.clear()
        client.post(f"{COMMENTS}/typing", json={"resource_type": "task", "resource_id": created["id"]},
                    headers=people["admin"])
        posted = client.post(COMMENTS, json={"resource_type": "task", "resource_id": created["id"],
                                             "body": "@Mara Manager have a look"}, headers=people["admin"])
        assert posted.status_code == 201
        hints = [call for call in live_calls if call[1]["type"] in ("typing", "thread")]
        assert {call[0] for call in hints} == {"*"}
        assert {call[1]["type"] for call in hints} == {"typing", "thread"}
        # The mention itself is a notification, to the person named only.
        notes = [call for call in live_calls if call[1]["type"] == "notification"]
        assert [call[0] for call in notes] == [str(_user_id("manager"))]
    finally:
        from src.core.data.db import session_scope
        from src.models.business import Task
        from src.models.content import Comment

        with session_scope() as session:
            session.query(Comment).filter(Comment.resource_id == created["id"]).delete()
            session.query(Task).filter(Task.id == created["id"]).delete()


@pytest.mark.database
def test_a_direct_conversation_is_found_rather_than_made_twice(client, people, live_calls):
    client.get(CHANNELS, headers=people["analyst"])
    analyst = str(_user_id("analyst"))
    first = client.post(f"{PREFIX}/api/chat/direct", json={"user_id": analyst}, headers=people["admin"])
    assert first.status_code == 200
    dm = first.get_json()
    assert dm["kind"] == "DIRECT" and dm["name"] == "Ana Analyst"
    assert dm["other"]["id"] == analyst
    again = client.post(f"{PREFIX}/api/chat/direct", json={"user_id": str(_user_id("admin"))},
                        headers=people["analyst"]).get_json()
    assert again["id"] == dm["id"]
    assert again["can_manage"] is False

    # Nobody else can read it, and it cannot be renamed, left or joined by others.
    assert client.get(f"{CHANNELS}/{dm['id']}", headers=people["user"]).status_code == 404
    assert client.post(f"{CHANNELS}/{dm['id']}/leave", headers=people["admin"]).status_code == 400
    assert client.put(f"{CHANNELS}/{dm['id']}", json={"name": "x"}, headers=people["admin"]).status_code == 403
    assert client.post(f"{CHANNELS}/{dm['id']}/members", json={"member_ids": []},
                       headers=people["admin"]).status_code == 400
    assert _post(client, people["analyst"], dm["id"], "", attachment_ids=[]).status_code == 400

    with_preview = _post(client, people["analyst"], dm["id"], "Got a minute?")
    assert with_preview.status_code == 201
    listing = client.get(CHANNELS, headers=people["admin"]).get_json()
    row = next(item for item in listing["items"] if item["id"] == dm["id"])
    assert row["name"] == "Ana Analyst" and row["unread"] == 1
