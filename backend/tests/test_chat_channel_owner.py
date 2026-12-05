"""Team chat (§47): channels, direct messages, unread, search, reactions, presence: chat channel owner."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.chat_support import CHANNELS, _name, _post, _user_id, live_calls, people  # noqa: F401


@pytest.mark.database
def test_the_owner_renames_archives_and_manages_members(client, people, live_calls):
    for name in ("manager", "operator"):
        client.get(CHANNELS, headers=people[name])
    channel = client.post(CHANNELS, json={"name": _name(), "visibility": "PRIVATE"},
                          headers=people["manager"]).get_json()
    url = f"{CHANNELS}/{channel['id']}"
    operator = str(_user_id("operator"))

    added = client.post(f"{url}/members", json={"member_ids": [operator]}, headers=people["manager"])
    assert added.status_code == 200
    assert operator in {member["id"] for member in added.get_json()["members"]}

    # A member who is not the owner may add people but not rename or remove.
    assert client.put(url, json={"topic": "x"}, headers=people["operator"]).status_code == 403
    assert client.delete(f"{url}/members/{operator}", headers=people["operator"]).status_code == 403
    muted = client.put(url, json={"muted": True}, headers=people["operator"])
    assert muted.status_code == 403

    renamed = client.put(url, json={"name": f"{channel['name']}-2", "topic": "New topic", "muted": True},
                         headers=people["manager"]).get_json()
    assert renamed["name"].endswith("-2") and renamed["topic"] == "New topic" and renamed["muted"] is True

    removed = client.delete(f"{url}/members/{operator}", headers=people["manager"])
    assert operator not in {member["id"] for member in removed.get_json()["members"]}
    assert client.delete(f"{url}/members/{operator}", headers=people["manager"]).status_code == 404

    other = client.post(CHANNELS, json={"name": _name()}, headers=people["manager"]).get_json()
    assert client.put(url, json={"name": other["name"]}, headers=people["manager"]).status_code == 409

    assert client.delete(url, headers=people["manager"]).get_json()["archived"] is True
    assert _post(client, people["manager"], channel["id"], "anyone?").status_code == 409
    listing = client.get(CHANNELS, headers=people["manager"]).get_json()
    assert channel["id"] not in {item["id"] for item in listing["items"]}


@pytest.mark.database
def test_a_mention_in_a_private_channel_does_not_carry_the_message_outside_it(client, people, live_calls):
    """The notification body is the message: nobody outside the channel gets it."""
    from src.core.data.db import session_scope
    from src.models.platform import Notification

    private = client.post(CHANNELS, json={"name": _name(), "visibility": "PRIVATE"},
                          headers=people["admin"]).get_json()
    _post(client, people["admin"], private["id"], "@Otto Operator the secret plan")
    with session_scope() as session:
        assert session.scalar(select(Notification.id).where(
            Notification.user_id == _user_id("operator"),
            Notification.resource_id == private["id"])) is None
