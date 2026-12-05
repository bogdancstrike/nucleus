"""Report permissions and visualisations, who sees a report, and a report as the API returns it."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.core import sharing
from src.core.http.errors import NotFoundError
from src.core.utils.pagination import parse_uuid
from src.models.personal import Report

#: The polymorphic key reports share under.
KIND = "report"


#: Building and saving a report is its own privilege; reading one is not.
MANAGE_PERMISSION = "reports.manage"


VIEW_PERMISSION = "reports.view"


#: Publishing somebody else's reading material is a third thing again, and it
#: is the same permission saved searches use — one answer to "who may share".
SHARE_PERMISSION = "searches.share"


#: How a saved analysis may be drawn. Every one of these is a kind the chart
#: renderer already themes, so a saved report cannot name a picture the
#: platform has no way to paint.
VISUALIZATIONS = frozenset({
    "bar", "hbar", "line", "area", "pie", "multi-line", "stacked-area",
    "stacked-bar", "stacked-hbar", "treemap", "funnel", "scatter", "heatmap",
    "radar", "gauge", "table",
})


def _visible(session, report_id: Any, principal) -> Report:
    principal.require(VIEW_PERMISSION)
    identifier = parse_uuid(report_id, field="report_id")
    row = session.scalars(
        select(Report)
        .options(selectinload(Report.owner))
        .where(
            Report.id == identifier,
            Report.deleted_at.is_(None),
            sharing.visibility(Report, KIND, principal),
        )
    ).unique().one_or_none()
    if row is None:
        # The same answer as "you may not see it": whether a private report
        # exists is itself information (§76).
        raise NotFoundError("That report does not exist or is private.")
    return row


def _owned(session, report_id: Any, principal) -> Report:
    row = _visible(session, report_id, principal)
    sharing.require_owner(row, principal, kind="report")
    return row
