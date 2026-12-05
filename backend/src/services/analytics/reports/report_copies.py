"""Removing, duplicating and running a saved report."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.models.personal import Report
from src.services.analytics import analysis
from src.services.analytics.reports.access import KIND, MANAGE_PERMISSION, _owned, _visible
from src.services.analytics.reports.report_rows import _serialize, _state
from src.services.analytics.reports.validation import definition


def remove(session, report_id: Any, *, principal) -> None:
    principal.require(MANAGE_PERMISSION)
    row = _owned(session, report_id, principal)
    before = _state(row)
    row.deleted_at = now()
    audit.record(
        session, action="DELETE", resource_type=KIND, resource_id=row.id,
        resource_label=row.name, principal=principal, before=before,
        message=f"deleted report {row.name}", activity=False,
    )


def duplicate(session, report_id: Any, *, principal) -> dict[str, Any]:
    """A member's own copy of somebody else's report.

    The way a reader who is not the owner gets a version they can change —
    which is what keeps "only the owner writes" from being a dead end.
    """
    principal.require(MANAGE_PERMISSION)
    source = _visible(session, report_id, principal)
    row = Report(
        name=f"{source.name} (copy)"[:200], description=source.description,
        resource_type=source.resource_type, owner_id=principal.user_id,
        organization_id=principal.organization_id, scope="PRIVATE",
        dimensions=list(source.dimensions or []), metrics=list(source.metrics or []),
        filters=source.filters, condition_tree=source.condition_tree,
        group_by=source.group_by, sort=source.sort, order=source.order,
        period=source.period, visualization=source.visualization,
        is_favorite=False, run_count=0,
    )
    session.add(row)
    session.flush()
    audit.record(
        session, action="CREATE", resource_type=KIND, resource_id=row.id,
        resource_label=row.name, principal=principal, after=_state(row),
        metadata={"duplicated_from": str(source.id)},
        message=f"duplicated report {source.name}", activity=False,
    )
    return _serialize(session, row, principal)


def run(session, report_id: Any, overrides: dict[str, Any] | None = None, *, principal) -> dict[str, Any]:
    """Execute a saved report through the shared analysis compiler.

    The stored definition is the input, not a second implementation: whatever
    the workspace would have computed for the same question is what a report
    of that question returns.
    """
    row = _visible(session, report_id, principal)
    row.run_count = int(row.run_count or 0) + 1
    row.last_run_at = now()
    session.flush()
    result = analysis.run(session, {**definition(row), **(overrides or {})}, principal=principal)
    return {"report": _serialize(session, row, principal), "result": result}
