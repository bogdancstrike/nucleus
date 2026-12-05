"""Adding files to a collection: validation, de-duplication and queuing ingestion."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ConflictError, NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.knowledge import ingest as ingest
from src.services.knowledge.collections.access import (
    MANAGE_PERMISSION,
    MAX_ADD,
    MAX_DOCUMENT_BYTES,
    USE_PERMISSION,
    _owned,
)
from src.services.knowledge.collections.document_views import serialize_document


def add_documents(session, ident: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Put files of the file manager in the collection and start reading them.

    The caller commits; `start_pending` then spawns the work, so a job never
    looks for a row still inside this transaction.
    """
    from src.models.content import FileObject
    from src.models.content.knowledge import KnowledgeDocument

    principal.require(USE_PERMISSION, MANAGE_PERMISSION)
    row = _owned(session, ident, principal)
    raw = (payload or {}).get("file_ids") if isinstance(payload, dict) else None
    if not isinstance(raw, (list, tuple)) or not raw:
        raise ValidationError("Name the files to add.", details={"field": "file_ids"})
    if len(raw) > MAX_ADD:
        raise ValidationError(f"At most {MAX_ADD} files at once.", details={"count": len(raw)})
    ids = list(dict.fromkeys(parse_uuid(value, field="file_id") for value in raw))
    files = {
        f.id: f for f in session.scalars(
            select(FileObject).where(FileObject.id.in_(ids), FileObject.deleted_at.is_(None))
        ).unique().all()
    }
    missing = [str(i) for i in ids if i not in files]
    if missing:
        raise NotFoundError("One or more files do not exist.", details={"file_ids": missing})
    unready = [f.name for f in files.values() if f.status != "READY"]
    if unready:
        raise ConflictError("Those files are still uploading.", details={"files": unready})
    too_large = [f.name for f in files.values() if (f.size_bytes or 0) > MAX_DOCUMENT_BYTES]
    if too_large:
        raise ValidationError(
            "Those files are larger than the 50 MB a document may be.",
            details={"files": too_large, "maximum": MAX_DOCUMENT_BYTES},
        )
    unsupported = [f.name for f in files.values()
                   if storage_extension(f.name) not in ingest.SUPPORTED_EXTENSIONS]
    if unsupported:
        raise ValidationError(
            "Those files cannot be read for questions.",
            details={"files": unsupported, "supported": sorted(ingest.SUPPORTED_EXTENSIONS)},
        )

    existing = {
        d.file_id: d for d in session.scalars(
            select(KnowledgeDocument).where(KnowledgeDocument.collection_id == row.id,
                                            KnowledgeDocument.file_id.in_(ids))
        ).unique().all()
    }
    added: list[Any] = []
    for file_id in ids:
        if file_id in existing:
            continue
        document = KnowledgeDocument(collection_id=row.id, file_id=file_id,
                                     added_by_id=principal.user_id, status="QUEUED")
        session.add(document)
        session.flush()
        session.refresh(document)
        ingest.queue(session, document, principal=principal)
        added.append(document)
    row.updated_at = now()
    session.flush()
    if added:
        audit.record(session, action="UPDATE", resource_type="knowledge_collection",
                     resource_id=row.id, resource_label=row.name, principal=principal,
                     after={"added": [files[d.file_id].name for d in added]},
                     message=f"added {len(added)} file(s) to {row.name}")
    return {
        "added": [serialize_document(d) for d in added],
        "skipped": [str(i) for i in ids if i in existing],
        "pending": [str(d.id) for d in added],
    }


def storage_extension(name: str) -> str:
    from src.core.files import storage

    return storage.extension_of(name)


def start_pending(document_ids: list[str]) -> list[str]:
    """Spawn the reading of documents queued by a committed request."""
    return [ingest.start(UUID(str(i))) for i in document_ids]
