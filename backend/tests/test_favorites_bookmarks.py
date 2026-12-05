"""Bookmarks and recents: favorites bookmarks."""

from __future__ import annotations

import uuid

from src.services.records import favorites as service
from tests.favorites_support import (  # noqa: F401
    FAVORITES,
    _authenticate,
    _bookmark,
    _mine,
    pytestmark,
)
from tests.patching import patch_package


def test_a_bookmark_can_be_made_and_unmade(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    before = _mine(client, headers)["total"]
    listing = _bookmark(client, headers, label="Made and unmade")

    made = next(item for item in listing["items"] if item["label"] == "Made and unmade")
    assert listing["total"] == before + 1

    after = client.delete(f"{FAVORITES}/{made['id']}", headers=headers)
    assert after.status_code == 200
    assert after.get_json()["total"] == before


def test_starring_the_same_thing_twice_is_not_two_bookmarks(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    resource_id = str(uuid.uuid4())
    first = _bookmark(client, headers, resource_id=resource_id, label="Once")
    second = _bookmark(client, headers, resource_id=resource_id, label="Twice")

    try:
        # Idempotent, because a star is a toggle somebody double-clicks — and
        # the label is refreshed, so a renamed record shows its current name.
        assert second["total"] == first["total"]
        again = [item for item in second["items"] if item["resource_id"] == resource_id]
        assert len(again) == 1
        assert again[0]["label"] == "Twice"
    finally:
        for item in second["items"]:
            if item["resource_id"] == resource_id:
                client.delete(f"{FAVORITES}/{item['id']}", headers=headers)


def test_a_new_bookmark_lands_at_the_end(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    first = _bookmark(client, headers, label="Position one")
    second = _bookmark(client, headers, label="Position two")
    made = [
        item
        for item in second["items"]
        if item["label"] in ("Position one", "Position two")
    ]

    try:
        # Not at the top: the order is somebody's arrangement, and a new
        # bookmark jumping the queue would rearrange it for them.
        assert made[-1]["label"] == "Position two"
        assert made[-1]["position"] > made[0]["position"]
        assert first["total"] < second["total"]
    finally:
        for item in made:
            client.delete(f"{FAVORITES}/{item['id']}", headers=headers)


def test_the_order_is_the_one_somebody_arranged(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    listing = _bookmark(client, headers, label="Arrange A")
    listing = _bookmark(client, headers, label="Arrange B")
    mine = [item for item in listing["items"] if item["label"].startswith("Arrange ")]
    assert len(mine) == 2

    try:
        reversed_ids = [item["id"] for item in reversed(mine)]
        answer = client.put(
            f"{FAVORITES}/order", json={"order": reversed_ids}, headers=headers
        )
        assert answer.status_code == 200
        after = [
            item["label"]
            for item in answer.get_json()["items"]
            if item["label"].startswith("Arrange ")
        ]
        assert after == ["Arrange B", "Arrange A"]
    finally:
        for item in mine:
            client.delete(f"{FAVORITES}/{item['id']}", headers=headers)


def test_arranging_a_stale_list_is_refused_rather_than_half_applied(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.put(
        f"{FAVORITES}/order", json={"order": [str(uuid.uuid4())]}, headers=headers
    )
    # Half an arrangement is worse than none: a page that had not refreshed
    # would otherwise reshuffle what it could and leave the rest.
    assert answer.status_code == 400
    assert answer.get_json()["details"]["ids"]


def test_only_so_many_bookmarks(client, monkeypatch):
    patch_package(monkeypatch, service, "MAX_FAVORITES", 1)
    headers = _authenticate(monkeypatch)

    listing = _mine(client, headers)
    if listing["total"] >= 1:
        # Already at the patched limit, which is the state being tested.
        refused = client.post(
            FAVORITES,
            json={
                "resource_type": "ticket",
                "resource_id": str(uuid.uuid4()),
                "label": "One too many",
                "url": "/tickets/x",
            },
            headers=headers,
        )
        assert refused.status_code == 409
        # A shortcut bar with two hundred things in it is not a shortcut bar,
        # and the refusal names the number so somebody can tidy.
        assert refused.get_json()["details"]["maximum"] == 1
