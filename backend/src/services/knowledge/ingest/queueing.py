"""Queueing an ingest job and running it."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import iso, now
from src.services.knowledge.ingest.model import JOB_KIND, JOB_QUEUE


def _line(message: str, level: str = "INFO") -> dict[str, Any]:
    return {"at": iso(now()), "level": level, "message": message}


def queue(session, document, *, principal=None) -> None:
    """Give a document a job and start reading it once the caller commits.

    The caller commits and then calls `start(document_id)`; spawning here would
    look for a row that is still inside this transaction.
    """
    from src.models.platform import BackgroundJob

    file = document.file
    job = BackgroundJob(
        reference=_reference(document),
        name=f"Read {file.name if file else 'document'}"[:200],
        kind=JOB_KIND,
        queue=JOB_QUEUE,
        status="QUEUED",
        priority="NORMAL",
        progress=0,
        total_units=1,
        processed_units=0,
        failed_units=0,
        attempt=1,
        max_attempts=1,
        initiated_by_id=getattr(principal, "user_id", None),
        initiated_by_label=getattr(principal, "full_name", None) or "System",
        organization_id=getattr(principal, "organization_id", None),
        payload={"document_id": str(document.id), "collection_id": str(document.collection_id)},
        log_lines=[_line(f"queued {file.name if file else ''}".strip())],
    )
    session.add(job)
    session.flush()
    document.job_id = job.id
    document.status = "QUEUED"
    document.error_code = None
    document.error_message = None
    session.flush()


def _reference(document) -> str:
    """`ING-<document>-<n>`: unique without asking the table.

    A sequence read from `MAX(reference)` raced when several files of one drop
    were added at the same moment — two requests read the same maximum and the
    second insert hit the unique index. The document id is already unique; a
    short random tail keeps each reprocess its own job.
    """
    from uuid import uuid4

    return f"ING-{document.id.hex[:12].upper()}-{uuid4().hex[:4].upper()}"
