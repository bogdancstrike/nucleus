"""Connected systems (§26): what this platform talks to, and whether it works: integrations secrets audit."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.integrations_support import (  # noqa: F401
    INTEGRATIONS,
    _any,
    _authenticate,
    _restore,
    pytestmark,
)


def test_the_audit_row_carries_names_and_not_values(client, monkeypatch):
    """An audit trail holding the values would be the secret store nobody meant
    to build."""
    headers = _authenticate(monkeypatch)
    row = _any(client, headers)

    from src.models.platform import Integration

    with session_scope() as session:
        original = dict(
            (
                session.scalar(
                    select(Integration).where(Integration.id == uuid.UUID(row["id"]))
                ).configuration
                or {}
            )
        )

    client.put(
        f"{INTEGRATIONS}/{row['id']}",
        headers=headers,
        json={"configuration": {"secret_ref": "SUPER-SECRET-VALUE"}},
    )

    from src.models.platform import AuditLog

    with session_scope() as session:
        entry = session.scalar(
            select(AuditLog)
            .where(AuditLog.resource_type == "integration", AuditLog.resource_id == row["id"])
            .order_by(AuditLog.occurred_at.desc())
        )
    assert entry is not None
    assert "SUPER-SECRET-VALUE" not in repr(entry.state_after)
    assert "secret_ref" in repr(entry.state_after)
    _restore(row["id"], original)
