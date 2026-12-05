"""Shared fixtures and helpers for the users tests."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


def _claims(username: str, role: str) -> dict:
    return persona_claims(username, role, sid=f"users-{username}")


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token", lambda _token: _claims(username, role))
    return {"Authorization": f"Bearer users-{username}"}


def _user(username: str):
    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        return session.scalars(select(User).where(User.username == username)).one()


@pytest.fixture()
def restore_people(has_database):
    """Put every persona's role, status and groups back however the test ends."""
    if not has_database:
        yield
        return
    from src.core.data.db import session_scope
    from src.models.identity import User

    names = ("admin", "manager", "operator", "analyst", "user")
    with session_scope() as session:
        rows = session.scalars(select(User).where(User.username.in_(names))).unique().all()
        snapshot = {
            row.username: (row.role_id, row.status, [group.id for group in row.groups])
            for row in rows
        }
    yield
    with session_scope() as session:
        from src.models.identity import Group

        rows = session.scalars(select(User).where(User.username.in_(names))).unique().all()
        for row in rows:
            saved = snapshot.get(row.username)
            if not saved:
                continue
            row.role_id, row.status = saved[0], saved[1]
            row.groups = list(
                session.scalars(select(Group).where(Group.id.in_(saved[2]))).unique().all()
            ) if saved[2] else []


@pytest.fixture()
def manager_may_impersonate(has_database):
    """Grant MANAGER the impersonate permission, and take it back afterwards.

    By default only ADMINISTRATOR may impersonate, and nobody outranks them —
    so the rank check cannot fire with the shipped roles. It exists because
    roles are *editable* (§13): the moment somebody grants impersonation to a
    lower-ranked role, that check is the only thing standing between a support
    feature and privilege escalation. This is the test for that moment.
    """
    if not has_database:
        yield
        return
    from src.core.data.db import session_scope
    from src.models.identity import Role

    with session_scope() as session:
        role = session.scalars(select(Role).where(Role.code == "MANAGER")).one()
        original = list(role.permissions or [])
        role.permissions = sorted({*original, "users.impersonate"})
    yield
    with session_scope() as session:
        role = session.scalars(select(Role).where(Role.code == "MANAGER")).one()
        role.permissions = original
