"""A collection's documents: adding, reprocessing, removing, and reading a passage."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError, NotFoundError
from src.core.utils.pagination import parse_uuid
from src.services.knowledge import ingest as ingest
from src.services.knowledge.collections.access import (
    MANAGE_PERMISSION,
    USE_PERMISSION,
    _collection,
    _owned,
)
from src.services.knowledge.collections.document_views import _stalled, serialize_document


def documents(session, collection) -> list[dict[str, Any]]:
    from src.models.content.knowledge import KnowledgeDocument

    rows = session.scalars(
        select(KnowledgeDocument)
        .where(KnowledgeDocument.collection_id == collection.id)
        .order_by(KnowledgeDocument.created_at.desc())
    ).unique().all()
    return [serialize_document(row) for row in rows]


def _document(session, collection, document_id: Any):
    from src.models.content.knowledge import KnowledgeDocument

    identifier = parse_uuid(document_id, field="document_id")
    row = session.scalars(
        select(KnowledgeDocument).where(KnowledgeDocument.id == identifier,
                                        KnowledgeDocument.collection_id == collection.id)
    ).first()
    if row is None:
        raise NotFoundError("That document is not in this collection.", details={"id": str(identifier)})
    return row


def document_detail(session, ident: Any, document_id: Any, *, principal) -> dict[str, Any]:
    principal.require(USE_PERMISSION)
    collection = _collection(session, ident, principal)
    return serialize_document(_document(session, collection, document_id))


def reprocess(session, ident: Any, document_id: Any, *, principal) -> dict[str, Any]:
    principal.require(USE_PERMISSION, MANAGE_PERMISSION)
    collection = _owned(session, ident, principal)
    row = _document(session, collection, document_id)
    if row.status in ("QUEUED", "PARSING", "CHUNKING", "EMBEDDING") and not _stalled(row):
        raise ConflictError("That document is being read right now.", details={"status": row.status})
    ingest.queue(session, row, principal=principal)
    session.flush()
    return {**serialize_document(row), "pending": [str(row.id)]}


def remove_document(session, ident: Any, document_id: Any, *, principal) -> dict[str, Any]:
    """Take a file out of the collection. The file itself stays where it is."""
    principal.require(USE_PERMISSION, MANAGE_PERMISSION)
    collection = _owned(session, ident, principal)
    row = _document(session, collection, document_id)
    name = row.file.name if row.file else ""
    session.delete(row)
    session.flush()
    audit.record(session, action="UPDATE", resource_type="knowledge_collection",
                 resource_id=collection.id, resource_label=collection.name, principal=principal,
                 before={"removed": name}, message=f"removed {name} from {collection.name}",
                 activity=False)
    return {"id": str(document_id), "removed": True}
