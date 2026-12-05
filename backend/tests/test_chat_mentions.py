"""Team chat (§47): channels, direct messages, unread, search, reactions, presence: chat mentions."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from tests.chat_support import CHANNELS, COMMENTS, _name, _post, _user_id, live_calls, people  # noqa: F401


@pytest.mark.database
def test_a_mention_in_a_channel_notifies_the_person_named(client, people, live_calls):
    from src.core.data.db import session_scope
    from src.models.platform import Notification

    channel = client.post(CHANNELS, json={"name": _name()}, headers=people["admin"]).get_json()
    message = _post(client, people["admin"], channel["id"], "@Otto Operator please look").get_json()
    assert message["mentions"] == [str(_user_id("operator"))]

    with session_scope() as session:
        rows = session.scalars(select(Notification).where(
            Notification.user_id == _user_id("operator"),
            Notification.resource_id == channel["id"],
        )).all()
        assert len(rows) == 1
        assert rows[0].category == "MENTION"
        assert rows[0].link == f"/chat/{channel['id']}"
        assert "mentioned you in #" in rows[0].title

    # An edit that keeps the mention does not notify twice; one that adds a
    # person notifies only them.
    client.put(f"{COMMENTS}/{message['id']}",
               json={"body": "@Otto Operator please look, and @Ana Analyst too"}, headers=people["admin"])
    with session_scope() as session:
        assert session.scalar(select(Notification.id).where(
            Notification.user_id == _user_id("analyst"), Notification.resource_id == channel["id"])) is not None
        assert len(session.scalars(select(Notification).where(
            Notification.user_id == _user_id("operator"), Notification.resource_id == channel["id"])).all()) == 1


@pytest.mark.database
def test_a_picked_mention_with_a_long_name_is_still_resolved(client, people, monkeypatch):
    from src.services.collaboration import comments

    channel = client.post(CHANNELS, json={"name": _name()}, headers=people["admin"]).get_json()
    operator = str(_user_id("operator"))
    posted = _post(client, people["admin"], channel["id"], "@Otto Operator", mention_ids=[operator])
    assert posted.get_json()["mentions"] == [operator]
    # A picked id whose name is no longer in the text is not a mention.
    from src.core.data.db import session_scope

    with session_scope() as session:
        assert comments._mentioned(session, "nobody named here", [operator]) == []


@pytest.mark.database
def test_reactions_toggle_and_only_offered_ones_are_accepted(client, people, live_calls):
    channel = client.post(CHANNELS, json={"name": _name()}, headers=people["admin"]).get_json()
    message = _post(client, people["admin"], channel["id"], "Shipped!").get_json()
    url = f"{COMMENTS}/{message['id']}/reactions"

    first = client.post(url, json={"emoji": "🎉"}, headers=people["admin"]).get_json()
    assert first["reactions"] == [{"emoji": "🎉", "count": 1, "mine": True, "people": ["Ada Administrator"]}]
    second = client.post(url, json={"emoji": "🎉"}, headers=people["manager"]).get_json()
    assert second["reactions"][0]["count"] == 2 and second["reactions"][0]["mine"] is True
    undone = client.post(url, json={"emoji": "🎉"}, headers=people["admin"]).get_json()
    assert undone["reactions"][0]["count"] == 1 and undone["reactions"][0]["mine"] is False
    client.post(url, json={"emoji": "🎉"}, headers=people["manager"])
    gone = client.get(f"{COMMENTS}?resource_type=chat_channel&resource_id={channel['id']}",
                      headers=people["admin"]).get_json()
    assert gone["items"][0]["reactions"] == []
    assert "🎉" in gone["reactions"]

    refused = client.post(url, json={"emoji": "<script>"}, headers=people["admin"])
    assert refused.status_code == 400
    assert client.post(f"{COMMENTS}/{uuid4()}/reactions", json={"emoji": "👍"},
                       headers=people["admin"]).status_code == 404
    assert any(call[1].get("action") == "reaction" for call in live_calls)


@pytest.mark.database
def test_replies_are_read_as_a_thread_and_counted_on_their_parent(client, people, live_calls):
    channel = client.post(CHANNELS, json={"name": _name()}, headers=people["admin"]).get_json()
    parent = _post(client, people["admin"], channel["id"], "Release at five?").get_json()
    _post(client, people["manager"], channel["id"], "Yes", parent_id=parent["id"])
    _post(client, people["operator"], channel["id"], "Fine by me", parent_id=parent["id"])

    window = client.get(f"{COMMENTS}?resource_type=chat_channel&resource_id={channel['id']}&limit=20",
                        headers=people["admin"]).get_json()
    assert [item["body"] for item in window["items"]] == ["Release at five?"]
    assert window["items"][0]["reply_count"] == 2
    assert window["items"][0]["last_reply_at"] is not None

    thread = client.get(
        f"{COMMENTS}?resource_type=chat_channel&resource_id={channel['id']}&parent_id={parent['id']}",
        headers=people["admin"],
    ).get_json()
    assert [item["body"] for item in thread["items"]] == ["Yes", "Fine by me"]


@pytest.mark.database
def test_a_long_channel_is_read_newest_first_in_windows(client, people, live_calls):
    channel = client.post(CHANNELS, json={"name": _name()}, headers=people["admin"]).get_json()
    for index in range(5):
        _post(client, people["admin"], channel["id"], f"line {index}")
    base = f"{COMMENTS}?resource_type=chat_channel&resource_id={channel['id']}"

    latest = client.get(f"{base}&limit=2", headers=people["admin"]).get_json()
    assert [item["body"] for item in latest["items"]] == ["line 3", "line 4"]
    assert latest["has_more"] is True
    older = client.get(f"{base}&limit=10&before={latest['items'][0]['created_at']}",
                       headers=people["admin"]).get_json()
    assert [item["body"] for item in older["items"]] == ["line 0", "line 1", "line 2"]
    assert older["has_more"] is False

    assert client.get(f"{base}&limit=many", headers=people["admin"]).status_code == 400
    assert client.get(f"{base}&limit=5&before=yesterday", headers=people["admin"]).status_code == 400
