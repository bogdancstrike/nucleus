"""Sprints: list, detail, the backlog, burndown and velocity."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.work.sprints.metrics import (
    BACKLOG_LIMIT,
    CLOSED,
    MANAGE,
    READ,
    STATES,
    _points,
    _scope,
    _sprint,
    projects_of,
    scopes_of,
)
from src.services.work.sprints.sprint_summary import card, summary
from src.services.work.sprints.sprint_charts import burndown


def listing(session, args: dict[str, Any], *, principal) -> dict[str, Any]:
    from src.models.work.planning import Sprint

    principal.require(READ)
    statement = select(Sprint).where(Sprint.deleted_at.is_(None))
    project_id = args.get("project_id")
    if project_id:
        statement = statement.where(Sprint.project_id == parse_uuid(project_id, field="project_id"))
    state = (args.get("state") or "").upper()
    if state:
        if state not in STATES:
            raise ValidationError(f"A sprint is one of {', '.join(STATES)}.", details={"state": state})
        statement = statement.where(Sprint.state == state)
    rows = session.scalars(statement).all()
    scopes = scopes_of(session, [row.id for row in rows])
    projects = projects_of(session, rows)
    order = {"ACTIVE": 0, "PLANNED": 1, "COMPLETED": 2}
    rows = sorted(
        rows,
        key=lambda row: (
            order.get(row.state, 3),
            # Completed sprints newest first; the others soonest first.
            -(row.end_date.toordinal() if row.end_date else 0) if row.state == "COMPLETED"
            else (row.start_date.toordinal() if row.start_date else 10**7),
            row.name,
        ),
    )
    return {
        "items": [
            summary(session, row, scopes[row.id], projects=projects) for row in rows
        ],
        "can_manage": principal.can(MANAGE),
    }


def detail(session, sprint_id: Any, *, principal) -> dict[str, Any]:
    principal.require(READ)
    row = _sprint(session, sprint_id)
    tasks = _scope(session, row.id)
    return {
        **summary(session, row, tasks),
        "tasks": [card(task) for task in tasks],
        "burndown": burndown(session, row, tasks),
        "report": row.report,
        "can_manage": principal.can(MANAGE),
    }


def backlog(session, args: dict[str, Any], *, principal) -> dict[str, Any]:
    """Open work in no sprint, in the backlog's own order."""
    from src.models.business import Task

    principal.require(READ)
    statement = select(Task).where(
        Task.deleted_at.is_(None),
        Task.sprint_id.is_(None),
        Task.status.not_in(CLOSED),
        Task.kind != "EPIC",
    )
    project_id = args.get("project_id")
    if project_id:
        statement = statement.where(Task.project_id == parse_uuid(project_id, field="project_id"))
    term = (args.get("q") or "").strip()
    if term:
        like = f"%{term}%"
        statement = statement.where(Task.title.ilike(like) | Task.reference.ilike(like))
    total = session.scalar(select(func.count()).select_from(statement.subquery())) or 0
    rows = session.scalars(
        statement.order_by(Task.backlog_rank.asc(), Task.reference.asc()).limit(BACKLOG_LIMIT)
    ).unique().all()
    return {
        "items": [card(row) for row in rows],
        "total": total,
        "total_points": sum(_points(row.story_points) for row in rows),
        "can_manage": principal.can(MANAGE),
    }
