"""Bookmarks and recents: favorites trail."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.favorites_support import (  # noqa: F401
    FAVORITES,
    RECENTS,
    _authenticate,
    _bookmark,
    _mine,
    pytestmark,
)


def test_clearing_the_trail_leaves_the_bookmarks_alone(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    listing = _bookmark(client, headers, label="Survives a clear")
    made = next(item for item in listing["items"] if item["label"] == "Survives a clear")
    client.post(
        RECENTS,
        json={
            "resource_type": "ticket",
            "resource_id": str(uuid.uuid4()),
            "label": "Cleared",
            "url": "/tickets/x",
        },
        headers=headers,
    )

    try:
        cleared = client.delete(RECENTS, headers=headers)
        assert cleared.status_code == 200
        assert cleared.get_json()["cleared"] >= 1
        assert client.get(RECENTS, headers=headers).get_json()["total"] == 0

        # A bookmark was a decision; a recent was a by-product.
        assert any(item["id"] == made["id"] for item in _mine(client, headers)["items"])
    finally:
        client.delete(f"{FAVORITES}/{made['id']}", headers=headers)


def test_clearing_an_empty_trail_is_not_an_error(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    client.delete(RECENTS, headers=headers)
    again = client.delete(RECENTS, headers=headers)
    assert again.status_code == 200
    assert again.get_json()["cleared"] == 0


def test_somebody_elses_trail_is_not_visible(client, monkeypatch):
    from src.models.identity import User
    from src.models.personal import RecentItem

    headers = _authenticate(monkeypatch, "analyst", "analyst")
    with session_scope() as session:
        me = session.scalar(select(User).where(User.username == "analyst"))
        theirs = session.scalars(
            select(RecentItem.id).where(RecentItem.user_id != me.id).limit(20)
        ).all()
    assert theirs, "the seed has no other people's recents"

    listed = client.get(RECENTS, headers=headers).get_json()
    assert not ({item["id"] for item in listed["items"]} & {str(item) for item in theirs})
