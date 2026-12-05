"""The jobs list, one job, and retrying."""

from __future__ import annotations

from typing import Any

from src.core.utils.pagination import envelope, parse_page, parse_uuid
from src.core.data.query import apply_filters, apply_sort, count_of, facets_for
from src.core.data.repository import get_or_404
from src.services.platform.jobs.policy import (
    DEFAULT_COLUMNS,
    MANAGE_PERMISSION,
    MAX_LOG_LINES,
    VIEW_PERMISSION,
    _fields,
    _statement,
)
from src.services.platform.jobs.job_actions import summarise


def listing(session, args, *, principal) -> dict[str, Any]:
    """One page of the queue, filtered and faceted in PostgreSQL (§71)."""
    principal.require(VIEW_PERMISSION)
    fields = _fields()
    page = parse_page(args, default_sort="created_at")

    statement = apply_filters(_statement(), args, fields)
    total = count_of(session, statement)
    facets = facets_for(session, statement, fields)
    statement = apply_sort(statement, page, fields, default="created_at")
    rows = session.scalars(statement.offset(page.offset).limit(page.page_size)).all()

    return envelope(
        [summarise(row) for row in rows],
        total,
        page,
        fields=fields.describe(),
        facets=facets,
        columns=list(DEFAULT_COLUMNS),
        can_manage=principal.can(MANAGE_PERMISSION),
    )


def entry(session, job_id: str, *, principal) -> dict[str, Any]:
    """One job in full: its payload, its result and its own log lines."""
    principal.require(VIEW_PERMISSION)

    row = _job(session, job_id)
    return {
        **summarise(row),
        "payload": row.payload or {},
        "result": row.result or None,
        # Capped: a drawer is not a log viewer, and a runaway job's inline
        # lines would otherwise be the whole response.
        "log_lines": (row.log_lines or [])[:MAX_LOG_LINES],
        "log_truncated": len(row.log_lines or []) > MAX_LOG_LINES,
        "scheduled_task_id": str(row.scheduled_task_id) if row.scheduled_task_id else None,
        # So the drawer can send somebody to the request that started it.
        "correlation_hint": row.reference,
    }


def _job(session, job_id: str):
    from src.models.platform import BackgroundJob

    row = get_or_404(
        session, BackgroundJob, parse_uuid(job_id, field="id"), "That job does not exist."
    )
    return row
