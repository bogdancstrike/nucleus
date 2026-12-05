"""Running one ingest: convert, chunk, embed and record what happened."""

from __future__ import annotations

from typing import Any

from src.core.files import storage
from src.core.runtime import background
from src.core.utils.clock import now
from src.core.data.db import session_scope
from src.services.knowledge.ingest.chunking import chunk
from src.services.knowledge.ingest.embedding import store
from src.services.knowledge.ingest.model import IngestError
from src.services.knowledge.ingest.parsing import parse
from src.services.knowledge.ingest.queueing import _line


def start(document_id: Any) -> str:
    return background.spawn(lambda: run(document_id), name=f"ingest:{document_id}")


def run(document_id: Any) -> None:
    """Read one document. Owns its sessions and records every outcome."""
    from src.core.runtime import features
    from src.models.content.knowledge import KnowledgeDocument

    if not features.job_allowed("knowledge.ingest"):
        # Left queued: it is read when the feature is switched back on.
        return
    from src.models.platform import BackgroundJob

    started = now()
    with session_scope() as session:
        document = session.get(KnowledgeDocument, document_id)
        if document is None or document.status not in ("QUEUED", "FAILED", "READY"):
            return
        document.status = "PARSING"
        document.started_at = started
        job = session.get(BackgroundJob, document.job_id) if document.job_id else None
        if job is not None:
            job.status = "RUNNING"
            job.started_at = started
            job.progress = 10
            job.log_lines = [*(job.log_lines or []), _line(f"started ({background.mechanism()})")]
        file = document.file
        key, name = (file.storage_key or "", file.name) if file else ("", "")

    try:
        if not key:
            raise IngestError("FILE_MISSING", "The file this document points at is gone.")
        try:
            data = storage.for_config().get(key)
        except Exception as exc:  # noqa: BLE001 - any storage failure is the same answer here
            raise IngestError("FILE_MISSING", "The file's bytes are not in storage.") from exc
        parsed = parse(data, name)
        with session_scope() as session:
            document = session.get(KnowledgeDocument, document_id)
            document.status = "CHUNKING"
            if parsed.pages:
                document.pages = parsed.pages
        passages = chunk(parsed.sections)
        with session_scope() as session:
            document = session.get(KnowledgeDocument, document_id)
            document.status = "EMBEDDING"
            document.chunk_count = len(passages)
            job = session.get(BackgroundJob, document.job_id) if document.job_id else None
            if job is not None:
                job.progress = 50
                job.log_lines = [*(job.log_lines or []), _line(
                    f"parsed with {parsed.parser}: {len(parsed.sections)} sections"
                    + (f", {parsed.pages} pages" if parsed.pages else "")
                )]
        with session_scope() as session:
            document = session.get(KnowledgeDocument, document_id)
            outcome = store(session, document, parsed, passages)
            finished = now()
            document.status = "READY"
            document.ingested_at = finished
            job = session.get(BackgroundJob, document.job_id) if document.job_id else None
            if job is not None:
                job.status = "SUCCEEDED"
                job.progress = 100
                job.processed_units = 1
                job.finished_at = finished
                job.duration_ms = int((finished - started).total_seconds() * 1000)
                job.result = {**outcome, "ran_as": background.mechanism()}
                job.log_lines = [*(job.log_lines or []), _line(
                    f"stored {outcome['chunks']} passages, {outcome['embedded']} embedded"
                ), _line("finished")]
    except Exception as exc:  # noqa: BLE001 - the document records every outcome
        code = exc.code if isinstance(exc, IngestError) else "INGEST_FAILED"
        message = exc.message if isinstance(exc, IngestError) else f"{type(exc).__name__}: {exc}"[:500]
        with session_scope() as session:
            document = session.get(KnowledgeDocument, document_id)
            if document is None:
                return
            finished = now()
            document.status = "FAILED"
            document.error_code = code
            document.error_message = message
            job = session.get(BackgroundJob, document.job_id) if document.job_id else None
            if job is not None:
                job.status = "FAILED"
                job.finished_at = finished
                job.failed_units = 1
                job.duration_ms = int((finished - started).total_seconds() * 1000)
                job.error_message = f"{code}: {message}"[:500]
                job.log_lines = [*(job.log_lines or []), _line(f"failed: {code}", level="ERROR")]
