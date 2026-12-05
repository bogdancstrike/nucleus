"""Team chat (§47): channels, direct messages, unread, search, reactions, presence: chat channels."""

from __future__ import annotations

from uuid import uuid4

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


def test_chat_needs_a_bearer_token(client):
    assert client.get(CHANNELS).status_code == 401
    assert client.post(f"{PREFIX}/api/chat/direct", json={}).status_code == 401


@pytest.mark.database
def test_a_channel_is_created_with_its_owner_and_members(client, people, live_calls):
    for name in ("admin", "manager"):
        client.get(CHANNELS, headers=people[name])
    name = _name()
    created = client.post(CHANNELS, json={"name": f"#{name.upper()} ", "topic": "Launch plan",
                                          "member_ids": [str(_user_id("manager"))]},
                          headers=people["admin"])
    assert created.status_code == 201, created.get_json()
    channel = created.get_json()
    assert channel["name"] == name
    assert channel["topic"] == "Launch plan"
    assert channel["visibility"] == "PUBLIC"
    assert {member["role"] for member in channel["members"]} == {"OWNER", "MEMBER"}
    assert channel["can_manage"] is True and channel["can_post"] is True
    assert any(call[0] == "*" and call[1]["type"] == "chat.channel" for call in live_calls)

    duplicate = client.post(CHANNELS, json={"name": name}, headers=people["manager"])
    assert duplicate.status_code == 409

    listing = client.get(CHANNELS, headers=people["manager"]).get_json()
    mine = next(item for item in listing["items"] if item["id"] == channel["id"])
    assert mine["is_member"] is True and mine["member_count"] == 2


@pytest.mark.database
@pytest.mark.parametrize("payload, field", [
    ({"name": "   "}, "name"),
    ({"name": "x" * 90}, "name"),
    ({"name": "ok-name", "visibility": "SECRET"}, "visibility"),
    ({"name": "ok-name", "topic": "t" * 300}, "topic"),
    ({"name": "ok-name", "member_ids": "nobody"}, "member_ids"),
])
def test_a_channel_that_makes_no_sense_is_refused(client, people, payload, field):
    response = client.post(CHANNELS, json=payload, headers=people["admin"])
    assert response.status_code == 400
    assert response.get_json()["details"]["field"] == field


@pytest.mark.database
def test_adding_somebody_who_does_not_exist_is_not_found(client, people):
    response = client.post(CHANNELS, json={"name": _name(), "member_ids": [str(uuid4())]},
                           headers=people["admin"])
    assert response.status_code == 404


@pytest.mark.database
def test_a_private_channel_is_invisible_to_whoever_is_not_in_it(client, people, live_calls):
    client.get(CHANNELS, headers=people["user"])
    private = client.post(CHANNELS, json={"name": _name(), "visibility": "PRIVATE"},
                          headers=people["admin"]).get_json()

    listing = client.get(CHANNELS, headers=people["user"]).get_json()
    assert private["id"] not in {item["id"] for item in listing["items"]}
    assert client.get(f"{CHANNELS}/{private['id']}", headers=people["user"]).status_code == 404
    assert client.get(f"{COMMENTS}?resource_type=chat_channel&resource_id={private['id']}",
                      headers=people["user"]).status_code == 404
    assert _post(client, people["user"], private["id"], "hello?").status_code == 404
    # Only the members hear a private room change.
    assert all(call[0] != "*" for call in live_calls if call[1].get("channel_id") == private["id"])


@pytest.mark.database
def test_posting_in_a_public_channel_joins_it_and_counts_as_unread_for_the_others(
    client, people, live_calls
):
    client.get(CHANNELS, headers=people["operator"])
    channel = client.post(CHANNELS, json={"name": _name(), "member_ids": [str(_user_id("manager"))]},
                          headers=people["admin"]).get_json()

    posted = _post(client, people["operator"], channel["id"], "Morning — anything for me?")
    assert posted.status_code == 201, posted.get_json()
    detail = client.get(f"{CHANNELS}/{channel['id']}", headers=people["operator"]).get_json()
    assert detail["is_member"] is True

    _post(client, people["admin"], channel["id"], "@Mara Manager can you take the vendor call?")

    for_manager = client.get(CHANNELS, headers=people["manager"]).get_json()
    row = next(item for item in for_manager["items"] if item["id"] == channel["id"])
    assert row["unread"] == 2
    assert row["mentions"] == 1
    assert row["last_message"]["body"].startswith("@Mara Manager")
    assert for_manager["unread_total"] >= 2
    counts = client.get(f"{PREFIX}/notifications/counts", headers=people["manager"]).get_json()
    assert counts["chat_unread"] >= 2, "the Chat menu badge rides on the notification poll"

    # The author has read everything up to their own line — the operator's
    # earlier one included.
    for_admin = client.get(CHANNELS, headers=people["admin"]).get_json()
    assert next(item for item in for_admin["items"] if item["id"] == channel["id"])["unread"] == 0

    # The live hint names the conversation and reaches its members only.
    hints = [call for call in live_calls if call[1].get("type") == "thread"]
    assert hints and {call[0] for call in hints} <= {str(_user_id(name)) for name in ("admin", "manager", "operator")}

    read = client.post(f"{COMMENTS}/read", json={"resource_type": "chat_channel", "resource_id": channel["id"]},
                       headers=people["manager"])
    assert read.status_code == 200
    after = client.get(CHANNELS, headers=people["manager"]).get_json()
    assert next(item for item in after["items"] if item["id"] == channel["id"])["unread"] == 0

    from src.core.data.db import session_scope
    from src.services.collaboration import chat

    with session_scope() as session:
        assert chat.unread_total(session, _user_id("manager")) >= 0
