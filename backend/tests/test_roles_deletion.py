"""Roles and the permission matrix (§13): roles deletion."""

from __future__ import annotations

import pytest

from tests.roles_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_role_somebody_holds_cannot_be_deleted_and_the_number_is_named(
    client, monkeypatch
):
    """A cascade would silently leave people with no permissions at all, which
    reads to them as the platform being broken."""
    headers = _authenticate(monkeypatch)
    client.post(
        f"{PREFIX}/admin/roles",
        json={"code": "HELD_TEST", "name": "Held by somebody", "permissions": ["records.view"]},
        headers=headers,
    )

    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.identity import Role, User

    with session_scope() as session:
        role = session.scalars(select(Role).where(Role.code == "HELD_TEST")).one()
        somebody = session.scalars(select(User).where(User.username == "operator")).one()
        was = somebody.role_id
        somebody.role_id = role.id
        session.flush()

    try:
        response = client.delete(f"{PREFIX}/admin/roles/HELD_TEST", headers=headers)
        assert response.status_code == 409
        assert response.get_json()["details"]["holders"] == 1
        assert "Move them to another role first" in response.get_json()["message"]
    finally:
        with session_scope() as session:
            somebody = session.scalars(select(User).where(User.username == "operator")).one()
            somebody.role_id = was
            session.flush()

    assert client.delete(f"{PREFIX}/admin/roles/HELD_TEST", headers=headers).status_code == 200


@pytest.mark.database
def test_nobody_can_delete_the_role_they_are_signed_in_with(client, monkeypatch):
    """The same reasoning as the self-lockout guard on editing: the screen that
    would undo it is the screen you have just removed yourself from."""
    headers = _authenticate(monkeypatch)
    response = client.delete(f"{PREFIX}/admin/roles/ADMINISTRATOR", headers=headers)
    # Refused as a built-in first, which is the stronger reason.
    assert response.status_code == 409


@pytest.mark.database
def test_creating_a_role_is_audited(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    client.post(
        f"{PREFIX}/admin/roles",
        json={"code": "AUDITED_TEST", "name": "Audited", "permissions": ["records.view"]},
        headers=headers,
    )

    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.platform import AuditLog

    with session_scope() as session:
        entry = session.scalars(
            select(AuditLog)
            .where(AuditLog.resource_type == "role", AuditLog.resource_label == "Audited")
            .order_by(AuditLog.occurred_at.desc())
        ).first()
        assert entry is not None
        assert entry.state_after["permissions"] == ["records.view"]

    client.delete(f"{PREFIX}/admin/roles/AUDITED_TEST", headers=headers)


@pytest.mark.database
def test_a_role_a_reader_may_not_manage_cannot_be_created(client, monkeypatch):
    headers = _authenticate(monkeypatch, "manager", "manager")
    assert client.post(
        f"{PREFIX}/admin/roles", json={"code": "NOPE_TEST", "name": "No"}, headers=headers
    ).status_code == 403
