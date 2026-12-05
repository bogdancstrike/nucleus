"""Acknowledging an anomaly, if you may answer for the watch."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.services.analytics.metric_watches.detection import MANAGE, VIEW
from src.services.analytics.metric_watches.rows import _anomaly_dict


def acknowledge(session, anomaly_id: Any, *, principal) -> dict[str, Any]:
    from src.models.records_analytics import MetricAnomaly

    principal.require(VIEW)
    row = get_or_404(
        session,
        MetricAnomaly,
        parse_uuid(anomaly_id, field="anomaly_id"),
        "That alert does not exist.",
        details={"id": str(anomaly_id)},
    )
    _require_answerable(row.watch, principal)
    if row.status != "ACKNOWLEDGED":
        row.status = "ACKNOWLEDGED"
        row.acknowledged_at = now()
        row.acknowledged_by_id = principal.user_id
        audit.record(session, action="UPDATE", resource_type="metric_anomaly", resource_id=row.id,
                     resource_label=row.watch.name if row.watch else "", principal=principal,
                     before={"status": "OPEN"}, after={"status": "ACKNOWLEDGED"},
                     message="acknowledged an anomaly", activity=False)
        session.flush()
    return _anomaly_dict(row)


def _require_answerable(watch, principal) -> None:
    """Acknowledging silences an alert for everybody: the watch's owner, a
    recipient it notifies, or whoever manages alerts — not every reader."""
    from src.core.http.errors import ForbiddenError

    if watch is None:
        principal.require(MANAGE)
        return
    if principal.can(MANAGE):
        return
    people = {str(watch.owner_id), *(str(r) for r in (watch.recipient_ids or []))}
    if str(principal.user_id) not in people:
        raise ForbiddenError(
            "Only the watch's owner, its recipients or an alerts manager may acknowledge it.",
            details={"missing": [MANAGE]},
        )
