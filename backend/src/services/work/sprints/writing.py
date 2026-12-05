"""Creating, changing, removing and starting sprints."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import func, select

from src.core.utils.clock import now
from src.core.http.errors import ConflictError, NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.work.sprints.metrics import DEFAULT_LENGTH_DAYS, MANAGE, _scope, _sprint
from src.services.work.sprints.sprint_summary import summary
from src.services.work.timeline import as_day
from src.services.work.sprints.sprint_inputs import _audit, _body, _capacity, _check_window


def create(session, payload: Any, *, principal) -> dict[str, Any]:
    from src.models.business import Project
    from src.models.work.planning import Sprint

    principal.require(MANAGE)
    body = _body(payload)
    project_id = parse_uuid(body["project_id"], field="project_id") if body.get("project_id") else None
    if project_id and session.get(Project, project_id) is None:
        raise NotFoundError("No project with that id.", details={"project_id": str(project_id)})
    count = session.scalar(
        select(func.count()).select_from(Sprint).where(Sprint.project_id == project_id)
    ) or 0
    name = (body.get("name") or "").strip() or f"Sprint {count + 1}"
    start = as_day(body.get("start_date"))
    end = as_day(body.get("end_date"))
    if start and not end:
        end = start + timedelta(days=DEFAULT_LENGTH_DAYS - 1)
    _check_window(start, end)
    row = Sprint(
        project_id=project_id,
        name=name[:120],
        goal=(body.get("goal") or None),
        state="PLANNED",
        start_date=start,
        end_date=end,
        capacity_points=_capacity(body.get("capacity_points")),
        created_by_id=principal.user_id,
    )
    session.add(row)
    session.flush()
    _audit(session, row, "CREATE", principal, f"planned {row.name}")
    return summary(session, row, [])


def update(session, sprint_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    principal.require(MANAGE)
    row = _sprint(session, sprint_id)
    body = _body(payload)
    if "name" in body:
        name = (body.get("name") or "").strip()
        if not name:
            raise ValidationError("A sprint needs a name.", details={"name": ""})
        row.name = name[:120]
    if "goal" in body:
        row.goal = body.get("goal") or None
    if "start_date" in body:
        row.start_date = as_day(body.get("start_date"))
    if "end_date" in body:
        row.end_date = as_day(body.get("end_date"))
    if "capacity_points" in body:
        row.capacity_points = _capacity(body.get("capacity_points"))
    _check_window(row.start_date, row.end_date)
    session.flush()
    _audit(session, row, "UPDATE", principal, f"changed {row.name}")
    return summary(session, row)


def remove(session, sprint_id: Any, *, principal) -> dict[str, Any]:
    """Delete a sprint that has not started; its tasks go back to the backlog."""
    principal.require(MANAGE)
    row = _sprint(session, sprint_id)
    if row.state != "PLANNED":
        raise ConflictError(
            "Only a sprint that has not started can be deleted — complete it instead.",
            details={"state": row.state},
        )
    released = 0
    for task in _scope(session, row.id):
        task.sprint_id = None
        task.sprint_added_at = None
        released += 1
    row.deleted_at = now()
    session.flush()
    _audit(session, row, "DELETE", principal, f"deleted {row.name}")
    return {"id": str(row.id), "deleted": True, "released": released}
