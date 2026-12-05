"""Moving the tasks that depend on a moved task, and detecting loops."""

from __future__ import annotations

from collections import deque
from datetime import timedelta
from typing import Any

from sqlalchemy import select

from src.core.http.errors import NotFoundError
from src.core.utils.pagination import parse_uuid
from src.services.records import writes as record_writes
from src.services.work.timeline.spans import CLOSED, at_midnight, span_of


def _task(session, task_id: Any, field: str = "task_id"):
    from src.models.business import Task

    identifier = parse_uuid(task_id, field=field)
    row = session.scalars(
        select(Task).where(Task.id == identifier, Task.deleted_at.is_(None))
    ).unique().first()
    if row is None:
        raise NotFoundError("No task with that id.", details={field: str(task_id)})
    return row


def _shift_downstream(session, resource, row, *, principal) -> list[dict[str, Any]]:
    """Push every successor (transitively) just far enough, keeping its length."""
    from src.models.work.planning import TaskDependency

    moved: list[dict[str, Any]] = []
    queue = deque([row])
    seen = {row.id}
    guard = 0
    while queue and guard < 500:
        guard += 1
        current = queue.popleft()
        current_end = span_of(current)[1]
        for link in session.scalars(
            select(TaskDependency).where(TaskDependency.predecessor_id == current.id)
        ).all():
            succ = _task(session, link.successor_id)
            if succ.status in CLOSED:
                continue
            first, last, _planned = span_of(succ)
            earliest = current_end + timedelta(days=link.lag_days + 1)
            if first < earliest:
                delta = earliest - first
                record_writes.apply_values(
                    session, resource, succ,
                    {"start_date": at_midnight(first + delta), "due_date": at_midnight(last + delta)},
                    principal=principal,
                )
                moved.append({
                    "id": str(succ.id), "reference": succ.reference,
                    "start_date": (first + delta).isoformat(), "due_date": (last + delta).isoformat(),
                    "days": delta.days,
                })
            if succ.id not in seen or first < earliest:
                seen.add(succ.id)
                queue.append(succ)
    return moved


def _reaches(session, start, target) -> bool:
    """Whether `target` is downstream of `start`."""
    from src.models.work.planning import TaskDependency

    frontier = [start]
    seen = {start}
    while frontier:
        nexts = session.scalars(
            select(TaskDependency.successor_id).where(TaskDependency.predecessor_id.in_(frontier))
        ).all()
        frontier = []
        for item in nexts:
            if item == target:
                return True
            if item not in seen:
                seen.add(item)
                frontier.append(item)
    return False
