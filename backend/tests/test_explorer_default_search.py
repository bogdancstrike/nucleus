"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer default search."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.explorer_support import PREFIX, _authenticate, created_searches, preserved_defaults  # noqa: F401


@pytest.mark.database
def test_marking_a_second_search_as_default_demotes_the_first(
    client, monkeypatch, created_searches, preserved_defaults
):
    """One answer to "what should this list open with", per person per dataset.

    A second default is not refused: somebody marking one has changed their
    mind, and an error asking them to go and unmark the old one first is a
    chore with no decision in it (§46).
    """
    headers = _authenticate(monkeypatch)
    base = {
        "resource_type": "task", "scope": "PRIVATE", "sort": "due_date",
        "order": "asc", "columns": ["reference", "title"], "page_size": 25,
        "view_mode": "table", "is_default": True,
    }

    first = client.post(
        f"{PREFIX}/api/saved-searches", headers=headers,
        json={**base, "name": f"Explorer default A {uuid4()}"},
    )
    assert first.status_code == 201
    created_searches.append(first.get_json()["id"])
    assert first.get_json()["is_default"] is True

    second = client.post(
        f"{PREFIX}/api/saved-searches", headers=headers,
        json={**base, "name": f"Explorer default B {uuid4()}"},
    )
    created_searches.append(second.get_json()["id"])

    listed = {
        item["id"]: item
        for item in client.get(
            f"{PREFIX}/api/saved-searches?resource_type=task", headers=headers
        ).get_json()["items"]
    }
    assert listed[second.get_json()["id"]]["is_default"] is True
    assert listed[first.get_json()["id"]]["is_default"] is False
    # Exactly one, which is the property a list can rely on when it decides
    # what to open with.
    mine = [
        item for item in listed.values()
        if item["is_default"] and item["can_edit"]
    ]
    assert len(mine) == 1

    # A default of another dataset is a different question, so it stands.
    other = client.post(
        f"{PREFIX}/api/saved-searches", headers=headers,
        json={
            **base, "name": f"Explorer default C {uuid4()}",
            "resource_type": "ticket", "sort": "created_at",
            "columns": ["reference", "subject"],
        },
    )
    created_searches.append(other.get_json()["id"])
    assert other.get_json()["is_default"] is True
    still = client.get(
        f"{PREFIX}/api/saved-searches/{second.get_json()['id']}", headers=headers
    ).get_json()
    assert still["is_default"] is True

    # And promoting through an update demotes the same way a creation does.
    promoted = client.put(
        f"{PREFIX}/api/saved-searches/{first.get_json()['id']}", headers=headers,
        json={"is_default": True},
    )
    assert promoted.status_code == 200
    assert promoted.get_json()["is_default"] is True
    demoted = client.get(
        f"{PREFIX}/api/saved-searches/{second.get_json()['id']}", headers=headers
    ).get_json()
    assert demoted["is_default"] is False

    # Somebody else's default is somebody else's: the demotion is scoped to the
    # owner, and getting that clause wrong would quietly change what every
    # colleague's list opens with.
    viewer_headers = _authenticate(monkeypatch, "user", "viewer")
    theirs = client.post(
        f"{PREFIX}/api/saved-searches", headers=viewer_headers,
        json={**base, "name": f"Viewer default {uuid4()}"},
    )
    created_searches.append(theirs.get_json()["id"])
    assert theirs.get_json()["is_default"] is True

    _authenticate(monkeypatch)
    client.put(
        f"{PREFIX}/api/saved-searches/{second.get_json()['id']}", headers=headers,
        json={"is_default": True},
    )
    _authenticate(monkeypatch, "user", "viewer")
    assert client.get(
        f"{PREFIX}/api/saved-searches/{theirs.get_json()['id']}", headers=viewer_headers
    ).get_json()["is_default"] is True
