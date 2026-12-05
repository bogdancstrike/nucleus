"""Roles and the permission matrix (§13): roles matrix."""

from __future__ import annotations

import pytest

from tests.roles_support import PREFIX, _authenticate, restore_roles  # noqa: F401


def test_the_matrix_requires_a_bearer_token(client):
    assert client.get(f"{PREFIX}/admin/roles").status_code == 401
    assert client.put(f"{PREFIX}/admin/roles/VIEWER", json={}).status_code == 401


@pytest.mark.database
def test_reading_the_matrix_requires_roles_manage(client, monkeypatch):
    # MANAGER administers people but not the permission model itself.
    response = client.get(
        f"{PREFIX}/admin/roles", headers=_authenticate(monkeypatch, "manager", "manager")
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["roles.manage"]


@pytest.mark.database
def test_the_matrix_publishes_every_permission_the_code_checks_for(client, monkeypatch):
    from src.core.auth import ALL_PERMISSIONS

    body = client.get(f"{PREFIX}/admin/roles", headers=_authenticate(monkeypatch)).get_json()

    listed = {
        permission["code"]
        for group in body["permissions"]["groups"]
        for permission in group["permissions"]
    }
    # Every permission an endpoint can require appears on the screen that
    # grants it; nothing else does.
    assert listed == set(ALL_PERMISSIONS)
    assert body["permissions"]["total"] == len(ALL_PERMISSIONS)


@pytest.mark.database
def test_the_matrix_shows_what_is_in_force_not_the_shipped_defaults(
    client, monkeypatch, restore_roles
):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.identity import Role

    # Change the table behind the API's back, the way a migration or another
    # administrator would.
    with session_scope() as session:
        viewer = session.scalars(select(Role).where(Role.code == "VIEWER")).one()
        viewer.permissions = sorted({*viewer.permissions, "jobs.view"})

    body = client.get(f"{PREFIX}/admin/roles", headers=_authenticate(monkeypatch)).get_json()
    role = next(item for item in body["items"] if item["code"] == "VIEWER")

    assert "jobs.view" in role["permissions"]
    # And it says so: a role that has drifted from its defaults is marked.
    assert role["customised"] is True
    assert "jobs.view" not in role["default_permissions"]


@pytest.mark.database
def test_each_role_carries_how_many_people_hold_it(client, monkeypatch):
    body = client.get(f"{PREFIX}/admin/roles", headers=_authenticate(monkeypatch)).get_json()

    assert body["total"] > 0
    assert sum(item["user_count"] for item in body["items"]) > 0
    # Ordered strongest first, which is how the matrix reads left to right.
    ranks = [item["rank"] for item in body["items"]]
    assert ranks == sorted(ranks, reverse=True)
    assert body["your_role"] == "ADMINISTRATOR"
    assert next(item for item in body["items"] if item["code"] == "ADMINISTRATOR")["is_yours"]


@pytest.mark.database
def test_editing_a_role_changes_what_its_holders_may_do_on_the_next_request(
    client, monkeypatch, restore_roles
):
    """§13's acceptance criterion, asserted end to end rather than described."""
    headers = _authenticate(monkeypatch)

    # A viewer cannot reach the audit ledger…
    viewer_headers = _authenticate(monkeypatch, "user", "viewer")
    assert client.get(f"{PREFIX}/admin/audit", headers=viewer_headers).status_code == 403

    # …an administrator grants the permission…
    _authenticate(monkeypatch)
    granted = client.put(
        f"{PREFIX}/admin/roles/VIEWER",
        headers=headers,
        json={"permissions": ["records.view", "audit.view"]},
    )
    assert granted.status_code == 200
    assert set(granted.get_json()["permissions"]) == {"records.view", "audit.view"}

    # …and the very next request the viewer makes is allowed. No re-login, no
    # cache to invalidate: the permission came from the table.
    viewer_headers = _authenticate(monkeypatch, "user", "viewer")
    assert client.get(f"{PREFIX}/admin/audit", headers=viewer_headers).status_code == 200
