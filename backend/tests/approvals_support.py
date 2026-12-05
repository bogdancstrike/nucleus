"""Shared fixtures and helpers for the approvals tests."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.conftest import persona_claims
from src.config import Config
from src.core.data.db import session_scope


PREFIX = Config.API_PREFIX


APPROVALS = f"{PREFIX}/api/approvals"


@pytest.fixture()
def as_(monkeypatch):
    """Switch persona per call: `as_("admin")` returns headers for that persona."""
    roles = {"admin": "administrator", "manager": "manager", "operator": "operator",
             "analyst": "analyst", "user": "user"}
    current = {"name": "admin"}

    def claims(token):
        name = token.split("-", 1)[1]
        return persona_claims(name, roles[name], sid=f"apr-{name}")

    monkeypatch.setattr("src.core.auth.tokens.verify_token", claims)

    def headers(name: str):
        current["name"] = name
        return {"Authorization": f"Bearer apr-{name}"}

    return headers


def _value(body, name):
    return next(field["value"] for field in body["fields"] if field["name"] == name)


def _ticket_id():
    from src.models.business import Ticket

    with session_scope() as session:
        return str(session.scalars(select(Ticket.id).where(Ticket.deleted_at.is_(None),
                                                            Ticket.status == "OPEN",
                                                            Ticket.priority != "CRITICAL")).first())


def _remove_access_membership(permission: str, username: str) -> None:
    from src.models.identity import Group, User

    with session_scope() as session:
        group = session.scalars(select(Group).where(Group.slug == f"access-{permission.replace('.', '-')}")).first()
        user = session.scalars(select(User).where(User.username == username)).first()
        if group is not None and user in group.members:
            group.members.remove(user)


def _priority_rule(client, as_) -> str:
    made = client.post(f"{APPROVALS}/rules", json={
        "name": "Critical needs a lead (bulk)", "resource_type": "ticket", "field": "priority",
        "operator": "EQUALS", "value": "CRITICAL"}, headers=as_("manager"))
    assert made.status_code == 201, made.json
    return made.json["id"]
