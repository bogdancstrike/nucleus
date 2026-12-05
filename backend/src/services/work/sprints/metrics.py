"""Sprint states, points, scope and stats; a sprint and a card as the API returns them."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.http.errors import NotFoundError
from src.core.utils.pagination import parse_uuid

READ = "tasks.view"


MANAGE = "tasks.manage"


STATES = ("PLANNED", "ACTIVE", "COMPLETED")


CLOSED = ("DONE", "CANCELLED")


DEFAULT_LENGTH_DAYS = 14


STEP = 1024.0


_MIN_GAP = 1e-6


BACKLOG_LIMIT = 300


def _points(value: Any) -> float:
    return float(value) if value is not None else 0.0


def _sprint(session, sprint_id: Any):
    from src.models.work.planning import Sprint

    identifier = parse_uuid(sprint_id, field="sprint_id")
    row = session.scalars(
        select(Sprint).where(Sprint.id == identifier, Sprint.deleted_at.is_(None))
    ).first()
    if row is None:
        raise NotFoundError("No sprint with that id.", details={"sprint_id": str(sprint_id)})
    return row


def _scope(session, sprint_id) -> list:
    from src.models.business import Task

    return session.scalars(
        select(Task)
        .where(Task.sprint_id == sprint_id, Task.deleted_at.is_(None))
        .order_by(Task.board_position.asc(), Task.reference.asc())
    ).unique().all()


def stats(tasks: list) -> dict[str, Any]:
    """Points and counts over a sprint's scope; cancelled work counts for nothing."""
    live = [task for task in tasks if task.status != "CANCELLED"]
    done = [task for task in live if task.status == "DONE"]
    total = sum(_points(task.story_points) for task in live)
    finished = sum(_points(task.story_points) for task in done)
    return {
        "total_points": total,
        "done_points": finished,
        "remaining_points": total - finished,
        "total_tasks": len(live),
        "done_tasks": len(done),
    }


def scopes_of(session, sprint_ids: list) -> dict[Any, list]:
    """Every listed sprint's scope in one query — status and points only.

    The list used to load each sprint's full Task rows (with their eager
    joins) one sprint at a time, and its project with another query each.
    """
    from src.models.business import Task

    grouped: dict[Any, list] = {identifier: [] for identifier in sprint_ids}
    if not sprint_ids:
        return grouped
    for item in session.execute(
        select(Task.sprint_id, Task.status, Task.story_points)
        .where(Task.sprint_id.in_(sprint_ids), Task.deleted_at.is_(None))
    ):
        grouped[item.sprint_id].append(item)
    return grouped


def projects_of(session, rows: list) -> dict[Any, Any]:
    from src.models.business import Project

    ids = {row.project_id for row in rows if row.project_id}
    if not ids:
        return {}
    return {project.id: project for project in session.scalars(select(Project).where(Project.id.in_(ids)))}
