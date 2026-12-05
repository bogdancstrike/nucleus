"""Moving a document to another collection, passages and embeddings with it."""

from __future__ import annotations

from typing import Any

from sqlalchemy import false, or_, select, update

from src.core import audit
from src.core.http.errors import ConflictError, ValidationError
from src.services.knowledge.collections.access import MANAGE_PERMISSION, USE_PERMISSION, _owned
from src.services.knowledge.collections.document_store import _document
from src.services.knowledge.collections.document_views import serialize_document


def move_document(session, ident: Any, document_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    """Move one document. Nothing is read again: its passages carry their collection, and follow it.

    Needs the right to change both collections. A target that already holds the
    same file — or a file with the same bytes — is a 409, because two copies of
    one document would be cited twice for every answer they share.
    """
    from src.models.content import FileObject
    from src.models.content.knowledge import KnowledgeChunk, KnowledgeDocument

    principal.require(USE_PERMISSION, MANAGE_PERMISSION)
    payload = payload if isinstance(payload, dict) else {}
    source = _owned(session, ident, principal)
    row = _document(session, source, document_id)
    if payload.get("to_collection_id") in (None, ""):
        raise ValidationError("Choose the collection to move it to.", details={"field": "to_collection_id"})
    target = _owned(session, payload.get("to_collection_id"), principal)
    if target.id == source.id:
        raise ValidationError("It is already in that collection.", details={"field": "to_collection_id"})

    checksum = row.file.checksum if row.file else None
    twin = session.scalars(
        select(KnowledgeDocument.id).join(FileObject, FileObject.id == KnowledgeDocument.file_id)
        .where(KnowledgeDocument.collection_id == target.id,
               or_(KnowledgeDocument.file_id == row.file_id, FileObject.checksum == checksum if checksum else false()))
    ).first()
    if twin is not None:
        raise ConflictError(f"{target.name} already has this document.",
                            details={"collection_id": str(target.id), "document_id": str(twin)})

    row.collection_id = target.id
    session.execute(update(KnowledgeChunk).where(KnowledgeChunk.document_id == row.id)
                    .values(collection_id=target.id))
    session.flush()
    name = row.file.name if row.file else ""
    audit.record(session, action="UPDATE", resource_type="knowledge_collection", resource_id=target.id,
                 resource_label=target.name, principal=principal,
                 before={"collection_id": str(source.id), "document": name},
                 after={"collection_id": str(target.id), "document": name},
                 message=f"moved {name} from {source.name} to {target.name}", activity=False)
    return {**serialize_document(row), "moved_from": str(source.id)}
