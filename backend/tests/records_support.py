"""Shared fixtures and helpers for the records tests."""

from __future__ import annotations

from sqlalchemy import select

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


def _claims(username: str, role: str) -> dict:
    return persona_claims(username, role, sid=f"records-{username}")


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token", lambda _token: _claims(username, role))
    return {"Authorization": f"Bearer records-{username}"}


def _a_ticket():
    from src.core.data.db import session_scope
    from src.models.business import Ticket

    with session_scope() as session:
        return session.scalars(
            select(Ticket).where(Ticket.deleted_at.is_(None)).limit(1)
        ).one()
