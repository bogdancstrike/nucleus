"""An organisation as a list row: its people, departments and hierarchy."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.utils.clock import iso


def _people_by_organization(session, ids: list[Any]) -> dict[Any, int]:
    """People per organisation, in one query."""
    from src.models.identity import User

    if not ids:
        return {}
    rows = session.execute(
        select(User.organization_id, func.count())
        .where(User.organization_id.in_(ids), User.deleted_at.is_(None))
        .group_by(User.organization_id)
    ).all()
    return {key: int(count) for key, count in rows}


def _people_by_department(session, organization_id: Any = None) -> dict[Any, int]:
    """People per department, counted from where they actually sit.

    The whole reason this function exists rather than reading
    `departments.headcount`: that column was drawn at random before the users
    existed and said 116 for a department with nobody in it. `users
    .department_id` is the fact.
    """
    from src.models.identity import User

    statement = (
        select(User.department_id, func.count())
        .where(User.department_id.is_not(None), User.deleted_at.is_(None))
        .group_by(User.department_id)
    )
    if organization_id is not None:
        statement = statement.where(User.organization_id == organization_id)
    return {key: int(count) for key, count in session.execute(statement).all()}


def summarise(
    row,
    *,
    people: int = 0,
    departments: int = 0,
    teams: int = 0,
    commercial: bool = False,
) -> dict[str, Any]:
    """One organisation, as a table row.

    `commercial` gates the one field on this record that is nobody's business
    by default: `annual_revenue`. Reading the *structure* is directory
    information — where somebody sits, who manages them — and `users.view` is
    the right permission for it, which every role in the platform holds. What
    a tenant turns over is not, and shipping it to everybody who can open the
    staff directory would be a real over-exposure. Withheld rather than
    zeroed, so a reader can tell "not shown to you" from "nothing".
    """
    return {
        "id": str(row.id),
        "name": row.name,
        "slug": row.slug,
        "legal_name": row.legal_name,
        "industry": row.industry,
        "tier": row.tier,
        "status": row.status,
        "logo_url": row.logo_url,
        "website": row.website,
        "email": row.email,
        "phone": row.phone,
        "address_line": row.address_line,
        "city": row.city,
        "country": row.country,
        # What the *organisation record* claims, kept distinct from the number
        # of accounts the platform actually holds: a tenant of 4,000 staff with
        # 30 users is normal, and conflating them would make one of the two a
        # lie.
        "employee_count": int(row.employee_count or 0),
        **(
            {"annual_revenue": float(row.annual_revenue or 0.0)}
            if commercial
            else {}
        ),
        "people": people,
        "department_count": departments,
        "team_count": teams,
        "created_at": iso(row.created_at),
        "updated_at": iso(row.updated_at),
    }
