"""Retrying a failed job."""

from __future__ import annotations

from typing import Any

from src.core import audit, vocabulary
from src.core.utils.clock import iso, now
from src.core.http.errors import ConflictError
from src.services.platform.jobs.policy import MANAGE_PERMISSION, VIEW_PERMISSION
from src.services.platform.jobs.job_actions import (
    MAX_ALLOWED_ATTEMPTS,
    NOT_OURS_TO_RETRY,
    summarise,
)
from src.services.platform.jobs.listing_view import _job


def retry(session, job_id: str, *, principal) -> dict[str, Any]:
    """Queue this job for another attempt.

    The same row, not a new one: `attempt` goes up and the outcome is cleared,
    so `attempt 3 of 3` stays a fact somebody can read. A fresh row per retry
    would lose the connection between them and count one failure three times.

    Refused with the reason rather than silently ignored — a queue that appears
    to accept a retry and does nothing is worse than one that says no.
    """
    principal.require(VIEW_PERMISSION, MANAGE_PERMISSION)
    row = _job(session, job_id)

    if row.kind in NOT_OURS_TO_RETRY:
        raise ConflictError(
            f"{row.reference} is an {row.kind.lower()} and this console does not "
            f"retry those. {NOT_OURS_TO_RETRY[row.kind]}",
            details={"kind": row.kind, "instead": NOT_OURS_TO_RETRY[row.kind]},
        )
    if row.status not in vocabulary.JOB_TERMINAL:
        raise ConflictError(
            f"{row.reference} is {row.status.lower()} and has not finished — "
            "retrying it would run it twice over the same records.",
            details={"status": row.status, "retryable_from": list(vocabulary.JOB_TERMINAL)},
        )
    if row.attempt >= row.max_attempts:
        raise ConflictError(
            f"{row.reference} has used all {row.max_attempts} of its attempts. "
            "Grant it more if it should be tried again.",
            details={
                "attempt": row.attempt,
                "max_attempts": row.max_attempts,
                # Named so the refusal points at something that exists.
                "may_grant_up_to": MAX_ALLOWED_ATTEMPTS,
            },
        )

    before = {"status": row.status, "attempt": row.attempt}
    row.attempt += 1
    row.status = "QUEUED"
    row.progress = 0
    row.processed_units = 0
    row.failed_units = 0
    row.started_at = None
    row.finished_at = None
    row.duration_ms = None
    row.error_message = None
    row.result = None
    row.scheduled_for = now()
    # Appended rather than replaced: the previous attempt's lines are the
    # evidence of why this retry exists.
    row.log_lines = [
        *(row.log_lines or []),
        {
            "at": iso(now()),
            "level": "INFO",
            "message": f"attempt {row.attempt} queued by {principal.full_name or principal.username}",
        },
    ]

    audit.record(
        session,
        action="UPDATE",
        resource_type="background_job",
        resource_id=row.id,
        resource_label=row.reference,
        principal=principal,
        before=before,
        after={"status": row.status, "attempt": row.attempt},
        message=f"queued attempt {row.attempt} of {row.reference}",
    )
    session.flush()
    return summarise(row)
