"""The recent-activity strip (§35)."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso


def recent_activity(session, limit: int = 12, *, principal=None) -> list[dict[str, Any]]:
    """The newest entries this reader may see (`activity.readable_types`)."""
    from src.models.platform import ActivityEntry
    from src.services.collaboration.activity_access import readable_types

    statement = select(ActivityEntry)
    readable = readable_types(principal)
    if readable is not None:
        statement = statement.where(ActivityEntry.resource_type.in_(sorted(readable)))
    if principal is not None and principal.organization_id:
        statement = statement.where(ActivityEntry.organization_id == principal.organization_id)
    rows = session.scalars(
        statement.order_by(ActivityEntry.occurred_at.desc()).limit(limit)
    ).all()
    return [
        {
            "id": str(row.id),
            "kind": row.kind,
            "action": row.action,
            "actor": row.actor_label,
            "summary": row.summary,
            "resource_type": row.resource_type,
            "resource_id": row.resource_id,
            "resource_label": row.resource_label,
            "occurred_at": iso(row.occurred_at),
        }
        for row in rows
    ]
