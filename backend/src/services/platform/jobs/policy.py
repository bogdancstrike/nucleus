"""Job permissions, columns, and what may be retried, cancelled or re-attempted."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, func, select

from src.core import vocabulary
from src.core.data.query import Field, FieldSet, count_of

#: Reading the queue: what ran, and what it did.
VIEW_PERMISSION = "jobs.view"


#: Acting on it. Separate because a retry re-runs work against real rows.
MANAGE_PERMISSION = "jobs.manage"


#: How many inline log lines one job's detail returns. They are stored on the
#: row as JSON so the drawer needs no join; a runaway job could still carry
#: thousands, and a drawer is not a log viewer — `/admin/logs` is.
MAX_LOG_LINES = 200


def _fields() -> FieldSet:
    """Built lazily so importing this module does not pull the models at boot."""
    from src.models.platform import BackgroundJob

    return FieldSet(
        Field("created_at", BackgroundJob.created_at, kind="datetime", label="Queued"),
        Field("reference", BackgroundJob.reference, searchable=True, label="Reference"),
        Field("name", BackgroundJob.name, searchable=True),
        Field("kind", BackgroundJob.kind, kind="enum", facet=True, choices=vocabulary.JOB_KIND),
        # The queue is *not* a closed set — a deployment adds queues — so it is
        # faceted from the data rather than declared with choices.
        Field("queue", BackgroundJob.queue, kind="enum", facet=True),
        Field("status", BackgroundJob.status, kind="enum", facet=True,
              choices=vocabulary.JOB_STATUS),
        Field("priority", BackgroundJob.priority, kind="enum", facet=True,
              choices=vocabulary.PRIORITY),
        Field("progress", BackgroundJob.progress, kind="number"),
        Field("attempt", BackgroundJob.attempt, kind="number"),
        Field("duration_ms", BackgroundJob.duration_ms, kind="number", label="Duration (ms)"),
        Field("started_at", BackgroundJob.started_at, kind="datetime", label="Started"),
        Field("finished_at", BackgroundJob.finished_at, kind="datetime", label="Finished"),
        Field("initiated_by_label", BackgroundJob.initiated_by_label, searchable=True,
              facet=True, label="Started by"),
        Field("error_message", BackgroundJob.error_message, searchable=True, label="Error"),
        Field("id", BackgroundJob.id, kind="uuid", label="Job ID"),
    )


#: What the table shows before anybody configures it. `attempt` earns its place
#: because "failed" and "failed three times" are different problems.
DEFAULT_COLUMNS = ("created_at", "reference", "name", "status", "progress", "attempt")


def _statement() -> Select:
    from src.models.platform import BackgroundJob

    return select(BackgroundJob)


def catalogue(session, *, principal) -> dict[str, Any]:
    """The filter vocabulary and the counts the status strip shows."""
    principal.require(VIEW_PERMISSION)
    from src.models.platform import BackgroundJob

    fields = _fields()
    counted = dict(
        session.execute(
            select(BackgroundJob.status, func.count()).group_by(BackgroundJob.status)
        ).all()
    )
    return {
        "fields": fields.describe(),
        "default_columns": list(DEFAULT_COLUMNS),
        "default_sort": "created_at",
        # Every declared status, including the ones at nought: a filter that
        # appeared only once something broke is one people stop looking for.
        "statuses": [
            {"key": status, "count": int(counted.get(status, 0))}
            for status in vocabulary.JOB_STATUS
        ],
        "kinds": list(vocabulary.JOB_KIND),
        "total": count_of(session, _statement()),
        # What this reader may do, so the page can decide once rather than
        # per row whether to draw the controls at all.
        "can_manage": principal.can(MANAGE_PERMISSION),
    }
