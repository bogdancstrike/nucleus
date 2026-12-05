"""Collections: list, read, create, change, remove, and the overview."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, literal, or_, select

from src.core import sharing
from src.services.knowledge import ingest as ingest
from src.services.knowledge.collections.access import (
    KIND,
    MANAGE_PERMISSION,
    MAX_DOCUMENT_BYTES,
    USE_PERMISSION,
    _collection,
    _visible,
    visible_ids,
)
from src.services.knowledge.collections.collection_rows import _counts, _serialize_collection
from src.services.knowledge.collections.document_store import documents


def listing(session, args: dict[str, Any], *, principal) -> dict[str, Any]:
    from src.models.content.knowledge import KnowledgeCollection

    principal.require(USE_PERMISSION)
    statement = select(KnowledgeCollection).where(_visible(principal))
    text = str(args.get("q") or "").strip()
    if text:
        statement = statement.where(or_(
            KnowledgeCollection.name.ilike(f"%{text}%"),
            KnowledgeCollection.description.ilike(f"%{text}%"),
        ))
    scope = str(args.get("scope") or "").strip().lower()
    if scope == "mine":
        statement = statement.where(KnowledgeCollection.owner_id == principal.user_id)
    elif scope == "shared":
        statement = statement.where(KnowledgeCollection.owner_id != principal.user_id)
    rows = session.scalars(
        statement.order_by(func.coalesce(KnowledgeCollection.last_asked_at,
                                         KnowledgeCollection.updated_at).desc())
    ).unique().all()
    counts = _counts(session, [row.id for row in rows])
    return {
        "items": [_serialize_collection(row, principal, counts.get(row.id)) for row in rows],
        "total": len(rows),
        "can_create": principal.can(MANAGE_PERMISSION),
        "supported_extensions": sorted(ingest.SUPPORTED_EXTENSIONS),
        "max_document_bytes": MAX_DOCUMENT_BYTES,
    }


def detail(session, ident: Any, *, principal) -> dict[str, Any]:
    principal.require(USE_PERMISSION)
    row = _collection(session, ident, principal)
    counts = _counts(session, [row.id]).get(row.id)
    return {
        **_serialize_collection(row, principal, counts, sharing.members(session, KIND, row.id)),
        "documents": documents(session, row),
    }


def overview(session, *, principal) -> dict[str, Any]:
    """Headline numbers for the page header."""
    from src.models.content.knowledge import KnowledgeDocument, KnowledgeQuestion

    principal.require(USE_PERMISSION)
    ids = visible_ids(session, principal)
    counts = _counts(session, ids)
    asked = session.scalar(select(func.count()).select_from(KnowledgeQuestion)
                           .where(KnowledgeQuestion.user_id == principal.user_id)) or 0
    pending = session.scalar(select(func.count()).select_from(KnowledgeDocument).where(
        KnowledgeDocument.collection_id.in_(ids) if ids else literal(False),
        KnowledgeDocument.status.in_(("QUEUED", "PARSING", "CHUNKING", "EMBEDDING")))) or 0
    return {
        "collections": len(ids),
        "documents": sum(c["documents"] for c in counts.values()),
        "pages": sum(c["pages"] for c in counts.values()),
        "passages": sum(c["passages"] for c in counts.values()),
        "pending": pending,
        "questions": asked,
    }
