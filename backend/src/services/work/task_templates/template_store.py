"""Task templates: list, create, change."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.errors import NotFoundError
from src.core.pagination import parse_uuid
from src.services.work.sprints import MANAGE, READ, _points
from src.services.work.task_templates.template_fields import _apply_fields

FREQUENCIES = ("DAILY", "WEEKLY", "MONTHLY", "CUSTOM")


UNITS = ("DAY", "WEEK")


WEEKDAY_NAMES = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


#: A run makes at most this many occurrences per rule — a rule left untouched
#: for a year must not flood the board with a year of copies in one go.
MAX_CATCH_UP = 3


JOBS = {
    "work.recurring-tasks": ("Recurring tasks", "0 * * * *", "RECURRENCE", timedelta(hours=1)),
    "work.sprint-snapshots": ("Sprint burndown snapshots", "5 0 * * *", "SNAPSHOT", timedelta(hours=6)),
}


def _template(session, template_id: Any):
    from src.models.planning_templates import TaskTemplate

    identifier = parse_uuid(template_id, field="template_id")
    row = session.scalars(
        select(TaskTemplate).where(TaskTemplate.id == identifier, TaskTemplate.deleted_at.is_(None))
    ).first()
    if row is None:
        raise NotFoundError("No template with that id.", details={"template_id": str(template_id)})
    return row


def serialize_template(row) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "name": row.name,
        "title": row.title,
        "description": row.description,
        "kind": row.kind,
        "priority": row.priority,
        "estimate_hours": float(row.estimate_hours) if row.estimate_hours is not None else None,
        "story_points": _points(row.story_points) if row.story_points is not None else None,
        "checklist": row.checklist or [],
        "labels": list(row.labels or []),
        "cover_color": row.cover_color,
        "due_in_days": row.due_in_days,
        "usage_count": row.usage_count,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def templates(session, args: dict[str, Any], *, principal) -> dict[str, Any]:
    from src.models.planning_templates import TaskTemplate

    principal.require(READ)
    statement = select(TaskTemplate).where(TaskTemplate.deleted_at.is_(None))
    term = (args.get("q") or "").strip()
    if term:
        statement = statement.where(TaskTemplate.name.ilike(f"%{term}%") | TaskTemplate.title.ilike(f"%{term}%"))
    rows = session.scalars(statement.order_by(TaskTemplate.usage_count.desc(), TaskTemplate.name)).all()
    return {
        "items": [serialize_template(row) for row in rows],
        "can_manage": principal.can(MANAGE),
    }


def create_template(session, payload: Any, *, principal) -> dict[str, Any]:
    from src.models.planning_templates import TaskTemplate

    principal.require(MANAGE)
    body = payload if isinstance(payload, dict) else {}
    row = TaskTemplate(owner_id=principal.user_id, usage_count=0)
    _apply_fields(row, body, creating=True)
    session.add(row)
    session.flush()
    _audit_template(session, row, "CREATE", principal, f"created the task template {row.name}")
    return serialize_template(row)


def update_template(session, template_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    principal.require(MANAGE)
    row = _template(session, template_id)
    _apply_fields(row, payload if isinstance(payload, dict) else {}, creating=False)
    session.flush()
    _audit_template(session, row, "UPDATE", principal, f"changed the task template {row.name}")
    return serialize_template(row)


def _audit_template(session, row, action, principal, message) -> None:
    audit.record(
        session, action=action, resource_type="task_template", resource_id=row.id,
        resource_label=row.name, principal=principal, after={"name": row.name},
        message=message, activity=False,
    )
