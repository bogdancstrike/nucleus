"""Bookmarks and recents: favorites recents."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.records import favorites as service
from tests.favorites_support import (  # noqa: F401
    FAVORITES,
    RECENTS,
    _authenticate,
    _bookmark,
    _mine,
    pytestmark,
)
from tests.patching import patch_package


def test_somebody_elses_bookmark_is_not_there(client, monkeypatch):
    from src.models.identity import User
    from src.models.personal import Favorite

    headers = _authenticate(monkeypatch, "analyst", "analyst")
    with session_scope() as session:
        me = session.scalar(select(User).where(User.username == "analyst"))
        theirs = session.scalar(select(Favorite).where(Favorite.user_id != me.id))
    assert theirs is not None, "the seed has no other people's bookmarks"

    listed = _mine(client, headers)
    assert str(theirs.id) not in {item["id"] for item in listed["items"]}
    # 404 rather than 403: the reply must not confirm it exists.
    assert client.delete(f"{FAVORITES}/{theirs.id}", headers=headers).status_code == 404


def test_a_visit_is_recorded_and_counted_rather_than_appended(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    resource_id = str(uuid.uuid4())
    body = {
        "resource_type": "ticket",
        "resource_id": resource_id,
        "label": "Visited twice",
        "url": f"/tickets/{resource_id}",
    }

    first = client.post(RECENTS, json=body, headers=headers)
    assert first.status_code == 200
    client.post(RECENTS, json=body, headers=headers)

    listed = client.get(RECENTS, headers=headers).get_json()
    mine = [item for item in listed["items"] if item["resource_id"] == resource_id]
    # Upserted on the table's own unique constraint, so a place somebody works
    # accumulates a count rather than fifty rows.
    assert len(mine) == 1
    assert mine[0]["visit_count"] == 2


def test_the_recents_list_is_trimmed(client, monkeypatch):
    patch_package(monkeypatch, service, "MAX_RECENTS", 3)
    headers = _authenticate(monkeypatch)

    for index in range(5):
        resource_id = str(uuid.uuid4())
        client.post(
            RECENTS,
            json={
                "resource_type": "ticket",
                "resource_id": resource_id,
                "label": f"Trim {index}",
                "url": f"/tickets/{resource_id}",
            },
            headers=headers,
        )

    listed = client.get(RECENTS, headers=headers).get_json()
    # An unbounded by-product is a table that only grows.
    assert listed["total"] <= 3
    assert listed["kept"] == 3


def test_a_recent_says_whether_it_is_also_a_favourite(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    resource_id = str(uuid.uuid4())
    client.post(
        RECENTS,
        json={
            "resource_type": "ticket",
            "resource_id": resource_id,
            "label": "Recent and starred",
            "url": f"/tickets/{resource_id}",
        },
        headers=headers,
    )

    listing = _bookmark(
        client, headers, resource_id=resource_id, label="Recent and starred"
    )
    made = next(item for item in listing["items"] if item["resource_id"] == resource_id)

    try:
        listed = client.get(RECENTS, headers=headers).get_json()
        mine = next(item for item in listed["items"] if item["resource_id"] == resource_id)
        # So the page can offer "star this" on a recent without a request per
        # row.
        assert mine["is_favorite"] is True
    finally:
        client.delete(f"{FAVORITES}/{made['id']}", headers=headers)
