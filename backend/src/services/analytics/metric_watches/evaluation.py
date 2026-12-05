"""Evaluating watches, now or on the hourly job, and notifying on a new anomaly."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.analytics import jobs as analytics_jobs
from src.services.analytics.metric_watches.detection import (
    HISTORY,
    MANAGE,
    SEASON,
    SEASON_CYCLES,
    VIEW,
    judge,
)
from src.services.analytics.metric_watches.measurement import _resource, series
from src.services.analytics.metric_watches.rows import _anomaly_dict, _load, _watch_dict
from src.services.analytics.metric_watches.validation import _config
from src.services.analytics.metric_watches.watch_alerts import _notify


def evaluate(session, row, *, backfill: bool = False, notify: bool = True,
             until: datetime | None = None) -> dict[str, Any]:
    """Judge the latest points (or the whole visible history) and record anomalies."""
    from src.models.records_analytics import MetricAnomaly

    config = _config(row)
    try:
        points = series(session, config, until=until, points=HISTORY + int(row.window or 14)
                        if config["method"] == "zscore" else HISTORY + SEASON[row.granularity] * SEASON_CYCLES)
    except ValidationError as error:
        row.last_status, row.last_error, row.last_evaluated_at = "ERROR", error.message, now()
        session.flush()
        return {"status": "ERROR", "new": 0, "error": error.message}

    values = [float(p["value"]) for p in points]
    last = len(points) - 1
    indexes = range(max(0, last - HISTORY + 1), last + 1) if backfill else range(max(0, last - 1), last + 1)
    existing = {
        (a.bucket_at.astimezone(timezone.utc).isoformat())
        for a in session.scalars(select(MetricAnomaly).where(MetricAnomaly.watch_id == row.id))
    }
    created = []
    latest_verdict = None
    for index in indexes:
        verdict = judge(values, index, config, partial=index == last)
        if index == last:
            latest_verdict = verdict
        if verdict is None or not verdict["unusual"]:
            continue
        at = points[index]["at"]
        if at in existing:
            continue
        window = points[max(0, index - 20): index + 4]
        recent = index >= last - 1
        suppressed = None
        if row.muted:
            suppressed = "muted"
        elif row.snoozed_until and row.snoozed_until > now():
            suppressed = "snoozed"
        anomaly = MetricAnomaly(
            watch_id=row.id, bucket_at=datetime.fromisoformat(at), value=values[index],
            expected=verdict["expected"], stddev=verdict["stddev"], zscore=verdict["zscore"],
            direction=verdict["direction"], severity=verdict["severity"], series=window,
            status="OPEN" if recent else "ACKNOWLEDGED", notified=False, suppressed_reason=suppressed,
        )
        session.add(anomaly)
        session.flush()
        existing.add(at)
        created.append(anomaly)
        if notify and recent and suppressed is None:
            _notify(session, row, anomaly)
            anomaly.notified = True

    row.last_evaluated_at = now()
    row.last_value = values[last] if values else None
    row.last_error = None
    if not any(values):
        row.last_status = "NO_DATA"
    elif latest_verdict and latest_verdict["unusual"] or any(a.bucket_at >= datetime.fromisoformat(points[max(0, last - 1)]["at"]) for a in created):
        row.last_status = "ANOMALY"
    else:
        row.last_status = "OK"
    session.flush()
    return {"status": row.last_status, "new": len(created),
            "anomalies": [_anomaly_dict(a, include_series=False) for a in created]}


def evaluate_now(session, watch_id: Any, *, principal) -> dict[str, Any]:
    principal.require(VIEW)
    row = _load(session, watch_id)
    principal.require(_resource(row.dataset).permission)
    if str(row.owner_id) != str(principal.user_id):
        # A manual run notifies the watch's people; that is the owner's or an
        # alerts manager's call, not every reader's.
        principal.require(MANAGE)
    result = evaluate(session, row, notify=True)
    return {**result, "watch": _watch_dict(row, principal)}


@analytics_jobs.runner("analytics.anomaly-watch")
def _hourly_job(session) -> tuple[dict[str, Any], str, int]:
    outcome = evaluate_all(session)
    line = f"{outcome['watches']} watch(es) evaluated, {outcome['anomalies']} new anomal(ies)"
    return outcome, line, outcome["watches"]


def evaluate_all(session) -> dict[str, Any]:
    from src.models.records_analytics import MetricWatch

    rows = session.scalars(
        select(MetricWatch).where(MetricWatch.deleted_at.is_(None), MetricWatch.enabled.is_(True))
    ).all()
    made = 0
    for row in rows:
        made += evaluate(session, row, notify=True)["new"]
    return {"watches": len(rows), "anomalies": made}
