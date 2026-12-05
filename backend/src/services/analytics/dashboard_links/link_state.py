"""Link limits and permissions, applying a link's settings, and a link as the API returns it."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.http.errors import NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid

MANAGE = "dashboards.manage"


PUBLISH = "dashboards.publish"


#: How long an unlock grant lasts.
GRANT_SECONDS = 12 * 3600


#: Views per address per link per minute, and password tries per ten minutes.
VIEW_LIMIT = 60


UNLOCK_LIMIT = 8


#: The permissions a public view resolves widgets with — reading, and nothing else.
READ_ONLY = frozenset({"records.view", "reports.view"})


#: Widgets that answer a dataset question and can therefore be published.
PUBLIC_KINDS = {
    "KPI", "GAUGE", "ANALYTICS", "LIST", "TABLE", "LINE_CHART", "AREA_CHART", "BAR_CHART",
    "PIE_CHART", "HEATMAP", "CHART", "REPORT",
}


CHART_FOR = {
    "LINE_CHART": "line", "AREA_CHART": "area", "BAR_CHART": "bar", "PIE_CHART": "pie",
    "HEATMAP": "heatmap", "CHART": "bar",
}


def _owned_dashboard(session, dashboard_id: Any, principal):
    from src.services.analytics.dashboards import _owned

    return _owned(session, dashboard_id, principal)


def _link(session, dashboard_id, link_id: Any):
    from src.models.records_analytics import DashboardLink

    row = session.scalars(
        select(DashboardLink).where(
            DashboardLink.id == parse_uuid(link_id, field="link_id"),
            DashboardLink.dashboard_id == dashboard_id,
        )
    ).first()
    if row is None:
        raise NotFoundError("That link does not exist.", details={"id": str(link_id)})
    return row


def _object(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("The request must be a JSON object.")
    return payload


def _audit_state(row) -> dict[str, Any]:
    return {
        "label": row.label, "has_password": bool(row.password_hash),
        "expires_at": row.expires_at, "allow_embed": bool(row.allow_embed),
        "allowed_origins": list(row.allowed_origins or []),
    }
