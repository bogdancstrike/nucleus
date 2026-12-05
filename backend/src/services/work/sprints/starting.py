"""Starting a sprint, and the daily scope snapshot the burndown is drawn from."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.http.errors import ConflictError
from src.services.work.sprints.metrics import DEFAULT_LENGTH_DAYS, MANAGE, _scope, _sprint, stats
from src.services.work.sprints.sprint_summary import summary
from src.services.work.timeline import as_day
from src.services.work.sprints.sprint_inputs import _audit, _body, _check_window


def start(session, sprint_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    from src.models.work.planning import Sprint

    principal.require(MANAGE)
    row = _sprint(session, sprint_id)
    if row.state != "PLANNED":
        raise ConflictError(f"{row.name} has already started.", details={"state": row.state})
    running = session.scalars(
        select(Sprint).where(
            Sprint.deleted_at.is_(None), Sprint.state == "ACTIVE",
            Sprint.project_id == row.project_id if row.project_id else Sprint.project_id.is_(None),
        )
    ).first()
    if running is not None:
        raise ConflictError(
            f"{running.name} is still running — complete it before starting another.",
            details={"active_sprint_id": str(running.id)},
        )
    body = _body(payload)
    today = now().date()
    row.start_date = as_day(body.get("start_date")) or row.start_date or today
    row.end_date = as_day(body.get("end_date")) or row.end_date or row.start_date + timedelta(days=DEFAULT_LENGTH_DAYS - 1)
    if body.get("goal"):
        row.goal = body["goal"]
    _check_window(row.start_date, row.end_date)
    tasks = _scope(session, row.id)
    row.state = "ACTIVE"
    row.started_at = now()
    row.committed_points = Decimal(str(stats(tasks)["total_points"]))
    session.flush()
    snapshot(session, row, today)
    _audit(session, row, "UPDATE", principal, f"started {row.name}")
    return summary(session, row, tasks)


def snapshot(session, row, day: date) -> None:
    """Record (or refresh) one day of a sprint's burndown."""
    from src.models.work.planning import SprintSnapshot

    numbers = stats(_scope(session, row.id))
    existing = session.scalars(
        select(SprintSnapshot).where(SprintSnapshot.sprint_id == row.id, SprintSnapshot.day == day)
    ).first()
    if existing is None:
        existing = SprintSnapshot(sprint_id=row.id, day=day)
        session.add(existing)
    existing.total_points = Decimal(str(numbers["total_points"]))
    existing.done_points = Decimal(str(numbers["done_points"]))
    existing.remaining_points = Decimal(str(numbers["remaining_points"]))
    existing.total_tasks = numbers["total_tasks"]
    existing.done_tasks = numbers["done_tasks"]
    session.flush()
