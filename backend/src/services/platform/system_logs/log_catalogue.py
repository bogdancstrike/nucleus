"""The system-log list declaration: columns, filters, retention and the summary row."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, func, select

from src.core import vocabulary
from src.core.data.query import Field, FieldSet, count_of
from src.services.platform.system_logs.log_filters import PERMISSION


def _fields() -> FieldSet:
    """Built lazily so importing this module does not pull the models at boot."""
    from src.models.platform import SystemLog

    return FieldSet(
        Field("logged_at", SystemLog.logged_at, kind="datetime", label="When"),
        Field("level", SystemLog.level, kind="enum", facet=True,
              choices=vocabulary.LOG_LEVEL),
        Field("service", SystemLog.service, kind="enum", facet=True),
        Field("logger", SystemLog.logger, kind="enum", facet=True, searchable=True),
        Field("message", SystemLog.message, searchable=True),
        Field("environment", SystemLog.environment, kind="enum", facet=True),
        Field("host", SystemLog.host, kind="enum", facet=True),
        Field("status_code", SystemLog.status_code, kind="number", label="Status"),
        Field("duration_ms", SystemLog.duration_ms, kind="number", label="Duration (ms)"),
        # Searchable so pasting an id from an error screen into the one search
        # box finds the request — which is the whole point of the column.
        Field("correlation_id", SystemLog.correlation_id, searchable=True,
              label="Correlation ID"),
        Field("trace_id", SystemLog.trace_id, searchable=True, label="Trace ID"),
        Field("user_id", SystemLog.user_id, kind="uuid", label="User ID"),
        Field("id", SystemLog.id, kind="uuid", label="Line ID"),
    )


#: What the table shows before anybody configures it: when, how bad, where
#: from, and what happened. `duration_ms` and `status_code` earn their place
#: because this table's most common question is "which request was slow".
DEFAULT_COLUMNS = ("logged_at", "level", "service", "logger", "message")


def _statement() -> Select:
    from src.models.platform import SystemLog

    return select(SystemLog)


def summarise(row) -> dict[str, Any]:
    """One line, as a table row.

    No `context` and no `stack_trace`: see the module docstring. `duration_ms`
    is `Numeric` in the model, which serialises as a string unless it is made a
    float here — and a duration that sorts as text puts 9ms after 1000ms.
    """
    return {
        "id": str(row.id),
        "logged_at": row.logged_at.isoformat() if row.logged_at else None,
        "level": row.level,
        "service": row.service,
        "logger": row.logger,
        "message": row.message,
        "correlation_id": row.correlation_id,
        "trace_id": row.trace_id,
        "user_id": str(row.user_id) if row.user_id else None,
        "host": row.host,
        "environment": row.environment,
        "duration_ms": float(row.duration_ms) if row.duration_ms is not None else None,
        "status_code": row.status_code,
        # So a table can mark the expandable rows without fetching either.
        "has_context": bool(row.context),
        "has_stack_trace": bool(row.stack_trace),
    }


def catalogue(session, *, principal) -> dict[str, Any]:
    """The filter vocabulary, from the same declaration the SQL is built from."""
    principal.require(PERMISSION)
    from src.models.platform import SystemLog

    fields = _fields()
    # The counts per level, over everything rather than over the current
    # filter: they are what the level chips show, and a chip whose number
    # changed when you clicked it would be a chip nobody trusts (§71).
    counts = dict(
        session.execute(
            select(SystemLog.level, func.count()).group_by(SystemLog.level)
        ).all()
    )
    return {
        "fields": fields.describe(),
        "default_columns": list(DEFAULT_COLUMNS),
        "default_sort": "logged_at",
        "levels": [
            {"key": level, "count": int(counts.get(level, 0))}
            for level in vocabulary.LOG_LEVEL
        ],
        "retention_days": _retention(session),
        "total": count_of(session, _statement()),
    }


def _retention(session) -> int | None:
    """What `retention.log_days` says, or `None` if it has not been seeded.

    Read from the settings table rather than declared here: it is the same row
    `/admin/settings` edits, and a viewer that told somebody "kept for 30 days"
    while the setting said 90 would be a viewer lying about their own data.
    """
    from src.models.platform import SystemSetting

    row = session.scalar(
        select(SystemSetting).where(SystemSetting.key == "retention.log_days")
    )
    if row is None:
        return None
    value = (row.value or {}).get("value")
    return int(value) if isinstance(value, (int, float)) else None
