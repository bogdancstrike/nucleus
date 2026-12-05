"""Dashboards: a layout of widgets, saved and shared (§45, §67): dashboards home."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.dashboards_support import DASHBOARDS, _authenticate, scratch  # noqa: F401


@pytest.mark.database
def test_one_person_has_one_home(client, monkeypatch):
    """Two homes is a preference that cannot be honoured (§67)."""
    headers = _authenticate(monkeypatch)
    first = client.post(
        DASHBOARDS, json={"name": f"Home A {uuid4().hex[:6]}", "is_home": True}, headers=headers
    ).get_json()
    second = client.post(
        DASHBOARDS, json={"name": f"Home B {uuid4().hex[:6]}", "is_home": True}, headers=headers
    ).get_json()

    try:
        assert second["is_home"] is True
        reread = client.get(f"{DASHBOARDS}/{first['id']}", headers=headers).get_json()
        assert reread["is_home"] is False

        homes = [
            item
            for item in client.get(DASHBOARDS, headers=headers).get_json()["items"]
            if item["is_home"] and item["owner"]["name"] == "Ada Administrator"
        ]
        assert len(homes) == 1
    finally:
        for created in (first, second):
            client.delete(f"{DASHBOARDS}/{created['id']}", headers=headers)


@pytest.mark.database
def test_a_private_dashboard_is_invisible_to_a_colleague(client, monkeypatch, scratch):
    dashboard, _ = scratch

    other = _authenticate(monkeypatch, "manager", "manager")
    assert client.get(f"{DASHBOARDS}/{dashboard['id']}", headers=other).status_code == 404
    listed = client.get(DASHBOARDS, headers=other).get_json()
    assert dashboard["id"] not in {item["id"] for item in listed["items"]}


@pytest.mark.database
def test_a_public_dashboard_is_readable_by_everyone_and_writable_by_its_owner(
    client, monkeypatch, scratch
):
    dashboard, headers = scratch
    client.put(f"{DASHBOARDS}/{dashboard['id']}", json={"scope": "PUBLIC"}, headers=headers)

    other = _authenticate(monkeypatch, "manager", "manager")
    read = client.get(f"{DASHBOARDS}/{dashboard['id']}", headers=other)
    assert read.status_code == 200
    assert read.get_json()["can_edit"] is False

    # Only the owner writes — the same rule saved searches and reports follow.
    refused = client.put(
        f"{DASHBOARDS}/{dashboard['id']}", json={"name": "Theirs now"}, headers=other
    )
    assert refused.status_code == 403
    assert "owner" in refused.get_json()["message"].lower()


@pytest.mark.database
def test_the_delete_says_what_went(client, monkeypatch):
    """A request that reports failure having succeeded is worse than one that
    fails — so the body is asserted, not only that the row went."""
    headers = _authenticate(monkeypatch)
    created = client.post(
        DASHBOARDS, json={"name": f"Doomed {uuid4().hex[:6]}"}, headers=headers
    ).get_json()

    response = client.delete(f"{DASHBOARDS}/{created['id']}", headers=headers)
    assert response.status_code == 200
    assert response.get_json() == {
        "id": created["id"], "deleted": True, "name": created["name"],
    }
    assert client.get(f"{DASHBOARDS}/{created['id']}", headers=headers).status_code == 404


@pytest.mark.database
def test_home_is_this_readers_home_and_not_the_owners(client, monkeypatch, scratch):
    """The column records a preference belonging to whoever owns the dashboard.

    Published raw, it put a home marker on a colleague's public dashboard —
    which told the reader something false about their own settings (§67).
    """
    dashboard, headers = scratch
    client.put(
        f"{DASHBOARDS}/{dashboard['id']}",
        json={"is_home": True, "scope": "PUBLIC"},
        headers=headers,
    )

    mine = client.get(f"{DASHBOARDS}/{dashboard['id']}", headers=headers).get_json()
    assert mine["is_home"] is True

    theirs = client.get(
        f"{DASHBOARDS}/{dashboard['id']}", headers=_authenticate(monkeypatch, "manager", "manager")
    ).get_json()
    assert theirs["is_home"] is False
