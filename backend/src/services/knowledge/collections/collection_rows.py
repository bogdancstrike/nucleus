"""A collection as a list row: its counts and what the reader may do."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import func, select

from src.core.utils.clock import iso
from src.services.knowledge.collections.access import MANAGE_PERMISSION


COLORS = ("#2457D6", "#0E9F6E", "#C2410C", "#7C3AED", "#DB2777", "#0891B2", "#CA8A04")


def _counts(session, ids: list[UUID]) -> dict[UUID, dict[str, Any]]:
    from src.models.content.knowledge import KnowledgeDocument

    if not ids:
        return {}
    rows = session.execute(
        select(
            KnowledgeDocument.collection_id,
            KnowledgeDocument.status,
            func.count(),
            func.coalesce(func.sum(KnowledgeDocument.chunk_count), 0),
            func.coalesce(func.sum(KnowledgeDocument.pages), 0),
        )
        .where(KnowledgeDocument.collection_id.in_(ids))
        .group_by(KnowledgeDocument.collection_id, KnowledgeDocument.status)
    ).all()
    out: dict[UUID, dict[str, Any]] = {}
    for collection_id, status, count, chunks, pages in rows:
        entry = out.setdefault(collection_id, {"documents": 0, "ready": 0, "pending": 0,
                                               "failed": 0, "passages": 0, "pages": 0})
        entry["documents"] += count
        entry["passages"] += int(chunks)
        entry["pages"] += int(pages)
        if status == "READY":
            entry["ready"] += count
        elif status == "FAILED":
            entry["failed"] += count
        else:
            entry["pending"] += count
    return out


def _serialize_collection(row, principal, counts: dict[str, Any] | None = None,
                          members: list[dict[str, str]] | None = None) -> dict[str, Any]:
    counts = counts or {"documents": 0, "ready": 0, "pending": 0, "failed": 0, "passages": 0, "pages": 0}
    out = {
        "id": str(row.id),
        "name": row.name,
        "description": row.description or "",
        "scope": row.scope,
        "color": row.color or COLORS[0],
        "owner": {"id": str(row.owner_id) if row.owner_id else None,
                  "name": row.owner.full_name if row.owner else ""},
        "folder_id": str(row.folder_id) if row.folder_id else None,
        "counts": counts,
        "can_edit": row.owner_id == principal.user_id and principal.can(MANAGE_PERMISSION),
        "created_at": iso(row.created_at),
        "updated_at": iso(row.updated_at),
        "last_asked_at": iso(row.last_asked_at),
    }
    if members is not None:
        out["members"] = members
    return out
