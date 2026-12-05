"""Groups (§11): sets of people, and the permissions being in one adds: groups privilege boundary grants."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.groups_support import (  # noqa: F401
    GROUPS,
    _authenticate,
    _make,
    pytestmark,
)


def test_grants_are_stored_sorted_and_deduplicated(client, monkeypatch):
    """So two groups granting the same set store the same array, and a diff
    between them is about the permissions rather than the order they were
    clicked in."""
    headers = _authenticate(monkeypatch)
    group = _make(client, headers, "Tidy grants")

    answer = client.put(
        f"{GROUPS}/{group['id']}/grants",
        headers=headers,
        json={"permissions": ["records.view", "audit.view", "records.view"]},
    )
    assert answer.get_json()["permissions"] == ["audit.view", "records.view"]


def test_setting_the_same_grants_twice_is_quiet(client, monkeypatch):
    """An unchanged save should not write an audit row claiming a change."""
    headers = _authenticate(monkeypatch)
    group = _make(client, headers, "Unchanged grants")
    client.put(
        f"{GROUPS}/{group['id']}/grants", headers=headers, json={"permissions": ["audit.view"]}
    )

    from src.models.platform import AuditLog

    with session_scope() as session:
        before = len(
            session.scalars(
                select(AuditLog).where(
                    AuditLog.resource_type == "group", AuditLog.resource_id == group["id"]
                )
            ).all()
        )
    client.put(
        f"{GROUPS}/{group['id']}/grants", headers=headers, json={"permissions": ["audit.view"]}
    )
    with session_scope() as session:
        after = len(
            session.scalars(
                select(AuditLog).where(
                    AuditLog.resource_type == "group", AuditLog.resource_id == group["id"]
                )
            ).all()
        )
    assert after == before


def test_the_audit_row_names_what_moved(client, monkeypatch):
    """"The permissions changed" is the one audit message nobody can act on."""
    headers = _authenticate(monkeypatch)
    group = _make(client, headers, "Audited grants")
    client.put(
        f"{GROUPS}/{group['id']}/grants",
        headers=headers,
        json={"permissions": ["audit.view", "records.view"]},
    )
    client.put(
        f"{GROUPS}/{group['id']}/grants",
        headers=headers,
        json={"permissions": ["records.view", "logs.view"]},
    )

    from src.models.platform import AuditLog

    with session_scope() as session:
        row = session.scalar(
            select(AuditLog)
            .where(AuditLog.resource_type == "group", AuditLog.resource_id == group["id"])
            .order_by(AuditLog.occurred_at.desc())
        )
    assert row is not None
    assert "+logs.view" in row.message
    assert "-audit.view" in row.message
