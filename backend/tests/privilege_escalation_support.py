"""Shared fixtures and helpers for the privilege escalation tests."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from tests.personas import PREFIX
from src.core.data.db import session_scope


def _user_id(username: str):
    from src.models.identity import User

    with session_scope() as session:
        return session.scalars(select(User.id).where(User.username == username)).one()


def _granting_group(client, headers, grants: list[str]) -> dict:
    made = client.post(
        f"{PREFIX}/admin/groups",
        headers=headers("admin"),
        json={"name": f"Escalation probe {uuid.uuid4().hex[:6]}", "kind": "TEAM"},
    )
    assert made.status_code == 201, made.get_json()
    group = made.get_json()
    granted = client.put(
        f"{PREFIX}/admin/groups/{group['id']}/grants",
        headers=headers("admin"),
        json={"permissions": grants},
    )
    assert granted.status_code == 200, granted.get_json()
    return group
