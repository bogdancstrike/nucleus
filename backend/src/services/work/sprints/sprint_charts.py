"""Burndown and velocity: the two charts a sprint is judged by."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.utils.pagination import parse_uuid
from src.services.work.sprints.metrics import READ, _points, _scope, stats


def burndown(session, row, tasks: list | None = None) -> dict[str, Any]:
    """Ideal against actual, one point per day from the start to the end."""
    from src.models.work.planning import SprintSnapshot

    if not row.start_date or not row.end_date:
        return {"days": [], "ideal": [], "actual": [], "scope": []}
    tasks = _scope(session, row.id) if tasks is None else tasks
    snapshots = {
        item.day: item
        for item in session.scalars(
            select(SprintSnapshot).where(SprintSnapshot.sprint_id == row.id)
        ).all()
    }
    today = now().date()
    length = max(1, (row.end_date - row.start_date).days)
    committed = (
        _points(row.committed_points) if row.committed_points is not None
        else stats(tasks)["total_points"]
    )
    live = stats(tasks)
    days, ideal, actual, scope = [], [], [], []
    last: float | None = None
    last_scope: float | None = None
    for offset in range(length + 1):
        day = row.start_date + timedelta(days=offset)
        days.append(day.isoformat())
        ideal.append(round(committed * (1 - offset / length), 1))
        stop = row.completed_at.date() if row.completed_at else today
        if day > stop:
            actual.append(None)
            scope.append(None)
            continue
        if day == today and row.state == "ACTIVE":
            last, last_scope = live["remaining_points"], live["total_points"]
        elif day in snapshots:
            last = _points(snapshots[day].remaining_points)
            last_scope = _points(snapshots[day].total_points)
        actual.append(last)
        scope.append(last_scope)
    return {"days": days, "ideal": ideal, "actual": actual, "scope": scope, "committed": committed}


def velocity(session, args: dict[str, Any], *, principal) -> dict[str, Any]:
    """Committed against completed, for the last completed sprints."""
    from src.models.work.planning import Sprint

    principal.require(READ)
    statement = select(Sprint).where(Sprint.deleted_at.is_(None), Sprint.state == "COMPLETED")
    project_id = args.get("project_id")
    if project_id:
        statement = statement.where(Sprint.project_id == parse_uuid(project_id, field="project_id"))
    try:
        limit = max(1, min(24, int(args.get("limit") or 8)))
    except (TypeError, ValueError):
        limit = 8
    rows = session.scalars(statement.order_by(Sprint.end_date.desc().nulls_last()).limit(limit)).all()
    rows = list(reversed(rows))
    items = [
        {
            "id": str(row.id),
            "name": row.name,
            "end_date": row.end_date.isoformat() if row.end_date else None,
            "committed": _points(row.committed_points),
            "completed": _points(row.completed_points),
        }
        for row in rows
    ]
    completed = [item["completed"] for item in items]
    return {
        "items": items,
        "average": round(sum(completed) / len(completed), 1) if completed else 0.0,
    }
