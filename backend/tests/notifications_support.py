"""Shared fixtures and helpers for the notifications tests."""

from __future__ import annotations

from uuid import UUID, uuid4

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


def _claims(username: str, role: str) -> dict:
    return persona_claims(username, role, sid=f"notify-{username}")


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token", lambda _token: _claims(username, role))
    return {"Authorization": f"Bearer notify-{username}"}


@pytest.fixture()
def planted(has_database):
    """Notifications a test creates, removed however the test ends.

    The suite runs against the same PostgreSQL the application serves, so rows
    left behind become part of what the next person sees when they open the
    bell — and "notify-test 8f3c…" in a demo notification centre is not a demo
    anybody wants to show.
    """
    identifiers: list[UUID] = []
    yield identifiers

    if not has_database or not identifiers:
        return
    from sqlalchemy import delete as sql_delete

    from src.core.data.db import session_scope
    from src.models.platform import Notification

    with session_scope() as session:
        session.execute(sql_delete(Notification).where(Notification.id.in_(identifiers)))


def _user_id(username: str) -> UUID:
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        return session.scalars(select(User.id).where(User.username == username)).one()


def _plant(planted: list[UUID], *, username: str, count: int, **overrides) -> list[UUID]:
    """Write `count` notifications for `username` and register them for cleanup."""
    from src.core.data.db import session_scope
    from src.models.platform import Notification

    user_id = _user_id(username)
    created: list[UUID] = []
    with session_scope() as session:
        for index in range(count):
            row = Notification(
                id=uuid4(),
                user_id=user_id,
                category=overrides.get("category", "ASSIGNMENT"),
                severity=overrides.get("severity", "INFO"),
                title=overrides.get("title", f"notify-test {index}"),
                body="planted by the test suite",
                is_read=overrides.get("is_read", False),
                group_key=overrides.get("group_key", f"notify-test:{uuid4()}"),
            )
            session.add(row)
            created.append(row.id)
    planted.extend(created)
    return created
