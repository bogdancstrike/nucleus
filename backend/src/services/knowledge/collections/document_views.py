"""A knowledge document as the API returns it, stalled ingestion included."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import iso, now
from src.services.knowledge.collections.access import STALL_MINUTES


def _stalled(row) -> bool:
    if row.status not in ("QUEUED", "PARSING", "CHUNKING", "EMBEDDING"):
        return False
    since = row.started_at or row.created_at
    return since is not None and (now() - since).total_seconds() > STALL_MINUTES * 60


def serialize_document(row) -> dict[str, Any]:
    file = row.file
    return {
        "id": str(row.id),
        "collection_id": str(row.collection_id),
        "file": {
            "id": str(file.id) if file else None,
            "name": file.name if file else "(missing file)",
            "extension": file.extension if file else None,
            "kind": file.kind if file else None,
            "size_bytes": int(file.size_bytes or 0) if file else 0,
            "mime_type": file.mime_type if file else None,
        },
        "status": row.status,
        "stalled": _stalled(row),
        "parser": row.parser,
        "error_code": row.error_code,
        "error_message": row.error_message,
        "pages": row.pages,
        "chunk_count": int(row.chunk_count or 0),
        "embedded_count": int(row.embedded_count or 0),
        "warnings": list(row.warnings or []),
        "outline": list(row.outline or [])[:50],
        "job_id": str(row.job_id) if row.job_id else None,
        "added_at": iso(row.created_at),
        "ingested_at": iso(row.ingested_at),
    }
