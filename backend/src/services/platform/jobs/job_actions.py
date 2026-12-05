"""What may be done to a job (retry, cancel, more attempts) and its list row."""

from __future__ import annotations

from typing import Any

from src.core import vocabulary
from src.core.utils.clock import iso


#: The most attempts an operator may grant one job.
#:
#: A bound on the bound, because "retry until it works" is how a broken job
#: becomes a broken job that has written the same rows forty times. Ten is
#: generous for a real backlog and still a number somebody has to mean.
MAX_ALLOWED_ATTEMPTS = 10


#: Job kinds this console will not retry, because something else owns them.
#:
#: An export (§30) is the only one so far, and the reason is a decision made in
#: `services/exports`: a retry would re-run the stored query against rows that
#: have moved on since it was asked for, and hand somebody a file whose
#: reference says one moment and whose contents say another. `/exports` offers
#: "Request again" instead, which produces a new export and leaves the old
#: record alone. Two screens offering opposite answers about the same row is
#: the defect this constant exists to prevent.
NOT_OURS_TO_RETRY: dict[str, str] = {
    "EXPORT": "Exports are re-requested rather than retried, on /exports.",
    # The document row holds the reading's state; reprocessing it from its
    # collection re-queues both, where a retry here would move only the job.
    "INGEST": "Documents are reprocessed from their collection, on /ai/documents.",
}


def can_retry(row) -> bool:
    """Whether this job may be tried again.

    Three conditions. Only a *terminal* job can be retried — retrying a RUNNING
    one puts two runs on the same rows, which is how a queue console corrupts
    what it supervises. Only within `max_attempts`, or the bound the model
    declares is one nothing enforces. And only a kind this console owns: see
    `NOT_OURS_TO_RETRY`.

    A pure function of the row so the API, the page and the test all get the
    same answer from the same rule: a button that offers a retry the server
    refuses is worse than no button.
    """
    return (
        row.kind not in NOT_OURS_TO_RETRY
        and row.status in vocabulary.JOB_TERMINAL
        and row.attempt < row.max_attempts
    )


def can_cancel(row) -> bool:
    """Whether this job may be stopped. Only one that has not finished."""
    return row.status in vocabulary.JOB_CANCELLABLE


def can_allow_attempts(row) -> bool:
    """Whether this job could be granted more attempts.

    Offered only where it would change something: a job with attempts to spare
    does not need more, and one already at the ceiling cannot have them. So the
    control appears exactly where the retry refusal points at it.
    """
    return row.attempt >= row.max_attempts and row.max_attempts < MAX_ALLOWED_ATTEMPTS


def summarise(row) -> dict[str, Any]:
    """One job, as a table row.

    Carries `can_retry`, `can_cancel` and `can_allow_attempts` rather than
    leaving the browser to re-derive them: the rules live in one place, and a
    page that computed them itself would eventually disagree with the endpoint
    that enforces them.
    """
    return {
        "id": str(row.id),
        "reference": row.reference,
        "name": row.name,
        "kind": row.kind,
        "queue": row.queue,
        "status": row.status,
        "priority": row.priority,
        "progress": int(row.progress or 0),
        "total_units": int(row.total_units or 0),
        "processed_units": int(row.processed_units or 0),
        "failed_units": int(row.failed_units or 0),
        "attempt": int(row.attempt or 1),
        "max_attempts": int(row.max_attempts or 1),
        "started_at": iso(row.started_at),
        "finished_at": iso(row.finished_at),
        "scheduled_for": iso(row.scheduled_for),
        "duration_ms": int(row.duration_ms) if row.duration_ms is not None else None,
        "initiated_by_label": row.initiated_by_label,
        "error_message": row.error_message,
        "created_at": iso(row.created_at),
        "can_retry": can_retry(row),
        "can_cancel": can_cancel(row),
        "can_allow_attempts": can_allow_attempts(row),
    }
