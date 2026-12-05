"""Removing a department: where its people and children go."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ConflictError
from src.services.people.organizations.common import MANAGE_PERMISSION, VIEW_PERMISSION
from src.services.people.organizations.listing_view import _department


def remove_department(session, department_id: str, *, principal) -> dict[str, Any]:
    """Retire a department, refusing while anything is still inside it.

    Unlike a group — which is a set of people and can be dissolved — a
    department is a *place*: users and teams point at it, and the foreign keys
    cascade. A silent delete would take the teams with it and leave the people
    pointing at nothing, so this says what is in the way instead.
    """
    principal.require(VIEW_PERMISSION, MANAGE_PERMISSION)
    from src.models.identity import Department, Team, User

    row = _department(session, department_id)

    people = int(
        session.scalar(
            select(func.count())
            .select_from(User)
            .where(User.department_id == row.id, User.deleted_at.is_(None))
        )
        or 0
    )
    teams = int(
        session.scalar(
            select(func.count())
            .select_from(Team)
            .where(Team.department_id == row.id, Team.deleted_at.is_(None))
        )
        or 0
    )
    children = int(
        session.scalar(
            select(func.count())
            .select_from(Department)
            .where(Department.parent_id == row.id, Department.deleted_at.is_(None))
        )
        or 0
    )

    blocking = [
        label
        for label, count in (
            (f"{people} {'person' if people == 1 else 'people'}", people),
            (f"{teams} {'team' if teams == 1 else 'teams'}", teams),
            (f"{children} sub-{'department' if children == 1 else 'departments'}", children),
        )
        if count
    ]
    if blocking:
        raise ConflictError(
            f"{row.name} still has {', '.join(blocking)}. Move them first.",
            details={"people": people, "teams": teams, "children": children},
        )

    label = row.name
    row.deleted_at = now()
    audit.record(
        session,
        action="DELETE",
        resource_type="department",
        resource_id=row.id,
        resource_label=label,
        principal=principal,
        message=f"retired {label}",
    )
    session.flush()
    return {"deleted": True, "id": str(row.id), "name": label}
