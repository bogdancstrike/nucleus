"""Creating a department under an organisation or another department."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError, ValidationError
from src.services.people.organizations.common import (
    MANAGE_PERMISSION,
    MAX_DEPTH,
    VIEW_PERMISSION,
    _checked_code,
    _checked_name,
)
from src.services.people.organizations.listing_view import _department, _organization
from src.core.utils.cleaners import string_of


def create_department(
    session, organization_id: str, payload: dict[str, Any], *, principal
) -> dict[str, Any]:
    """Add a department, optionally inside another."""
    principal.require(VIEW_PERMISSION, MANAGE_PERMISSION)
    from src.models.identity import Department

    organization = _organization(session, organization_id)
    name = _checked_name(payload.get("name"))
    code = _checked_code(payload.get("code"))

    parent = None
    if payload.get("parent_id"):
        parent = _department(session, string_of(payload["parent_id"], field="parent_id"))
        if parent.organization_id != organization.id:
            raise ValidationError(
                "A department cannot sit inside one from another organization.",
                details={"parent_id": str(parent.id)},
            )
        if _depth_of(session, parent) + 1 >= MAX_DEPTH:
            raise ConflictError(
                f"{MAX_DEPTH} levels is as deep as the structure goes — "
                "past that nobody can read the indentation.",
                details={"max_depth": MAX_DEPTH},
            )

    clash = session.scalar(
        select(Department).where(
            Department.organization_id == organization.id,
            Department.code == code,
            Department.deleted_at.is_(None),
        )
    )
    if clash is not None:
        raise ConflictError(
            f"{organization.name} already has a {code} — {clash.name}.",
            details={"code": code, "existing": str(clash.id)},
        )

    row = Department(
        name=name,
        code=code,
        description=string_of(payload.get("description"), field="description").strip() or None,
        organization_id=organization.id,
        parent_id=parent.id if parent else None,
        cost_center=string_of(payload.get("cost_center"), field="cost_center").strip() or None,
        # Derived, always: see `_people_by_department`. Nobody is in it yet.
        headcount=0,
    )
    session.add(row)
    session.flush()

    audit.record(
        session,
        action="CREATE",
        resource_type="department",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        after={"name": row.name, "code": row.code, "parent_id": str(row.parent_id or "")},
        message=f"added {row.name} to {organization.name}",
    )
    return {
        "id": str(row.id),
        "name": row.name,
        "code": row.code,
        "parent_id": str(row.parent_id) if row.parent_id else None,
        "people": 0,
    }


def _depth_of(session, row) -> int:
    """How far down a department already sits.

    Walks upward with a visit set rather than trusting the structure: this is
    the function that has to be safe when a cycle exists, since it is what
    prevents one being created.
    """
    from src.models.identity import Department

    depth = 0
    seen = {row.id}
    current = row
    while current.parent_id is not None and depth < MAX_DEPTH + 2:
        if current.parent_id in seen:
            break
        seen.add(current.parent_id)
        current = session.get(Department, current.parent_id)
        if current is None:
            break
        depth += 1
    return depth
