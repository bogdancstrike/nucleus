"""One service's uptime history, bucketed to fit the chart."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from src.core.utils.clock import iso
from src.services.platform.health.incidents import _incidents, _uptime


#: Points past this and a line chart is a smear. Longer windows are bucketed
#: rather than truncated, because dropping the *end* of a window answers a
#: different question from the one that was asked.
MAX_POINTS = 180


def _moment(raw: str):
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def _service_history(row, since, until) -> dict[str, Any]:
    """One service's series and its incidents, inside the window."""
    points = []
    for entry in row.history or []:
        at = _moment(str(entry.get("at") or ""))
        if at is None or at < since or at > until:
            continue
        points.append({
            "at": at,
            "status": str(entry.get("status") or "UNKNOWN"),
            "latency_ms": float(entry.get("latency_ms") or 0),
        })
    points.sort(key=lambda point: point["at"])

    bucketed = _bucket(points, since, until)
    return {
        "key": row.key,
        "name": row.name,
        "category": row.category,
        "status": row.status,
        "latency_ms": float(row.latency_ms or 0),
        "uptime_percent": float(row.uptime_percent or 0),
        "message": row.message,
        "last_checked_at": iso(row.last_checked_at) if row.last_checked_at else None,
        "series": [
            {"at": iso(point["at"]), "status": point["status"], "latency_ms": point["latency_ms"]}
            for point in bucketed
        ],
        # Runs of not-healthy, as periods rather than as points: "unavailable
        # at 04:00, 05:00 and 06:00" is one incident, and listing it three
        # times is how a page makes an outage look like three.
        "incidents": _incidents(bucketed),
        # Over the *window*, and named as such — the column on the row is a
        # lifetime figure and the two disagreeing without saying so is how a
        # number gets quoted wrongly.
        "window_uptime_percent": _uptime(bucketed),
    }


def _bucket(points: list[dict[str, Any]], since, until) -> list[dict[str, Any]]:
    """At most `MAX_POINTS`, by taking the worst status and the mean latency."""
    if len(points) <= MAX_POINTS:
        return points
    span = (until - since).total_seconds() or 1
    width = span / MAX_POINTS
    buckets: dict[int, list[dict[str, Any]]] = {}
    for point in points:
        index = int((point["at"] - since).total_seconds() // width)
        buckets.setdefault(index, []).append(point)

    out = []
    for index in sorted(buckets):
        group = buckets[index]
        out.append({
            "at": group[0]["at"],
            # The worst, not the commonest: an outage inside a bucket is an
            # outage, and a majority vote rounds it away.
            "status": min(group, key=lambda point: _RANK.get(point["status"], 0))["status"],
            "latency_ms": sum(point["latency_ms"] for point in group) / len(group),
        })
    return out


#: Worst first, so `min` picks the worst status in a bucket.
_RANK = {"UNAVAILABLE": 0, "DEGRADED": 1, "UNKNOWN": 2, "HEALTHY": 3}
