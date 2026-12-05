"""Groups: list, one group, create."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.utils.naming import initials
from src.core.utils.pagination import envelope, parse_page, parse_uuid
from src.core.data.query import apply_filters, apply_sort, count_of, facets_for
from src.core.data.repository import get_or_404
from src.services.people.groups.checks import (
    GRANTS_PERMISSION,
    MAX_MEMBERS,
    MEMBERS_PERMISSION,
    VIEW_PERMISSION,
)
from src.services.people.groups.group_catalogue import (
    DEFAULT_COLUMNS,
    _fields,
    _statement,
    summarise,
)


def _member_counts(session, ids: list[Any]) -> dict[Any, int]:
    """Members per group, in one query.

    A page of twenty groups should not be twenty counts — and a relationship
    length read per row is exactly that, with the rows loaded as well.
    """
    from src.models.identity import user_groups

    if not ids:
        return {}
    rows = session.execute(
        select(user_groups.c.group_id, func.count())
        .where(user_groups.c.group_id.in_(ids))
        .group_by(user_groups.c.group_id)
    ).all()
    return {group_id: int(count) for group_id, count in rows}


def listing(session, args, *, principal) -> dict[str, Any]:
    """One page of groups, filtered and faceted in PostgreSQL (§71)."""
    principal.require(VIEW_PERMISSION)
    fields = _fields()
    page = parse_page(args, default_sort="name", default_order="asc")

    statement = apply_filters(_statement(), args, fields)
    total = count_of(session, statement)
    facets = facets_for(session, statement, fields)
    statement = apply_sort(statement, page, fields, default="name")
    rows = session.scalars(statement.offset(page.offset).limit(page.page_size)).all()

    counts = _member_counts(session, [row.id for row in rows])
    return envelope(
        [summarise(row, members=counts.get(row.id, 0)) for row in rows],
        total,
        page,
        fields=fields.describe(),
        facets=facets,
        columns=list(DEFAULT_COLUMNS),
        can_manage_members=principal.can(MEMBERS_PERMISSION),
        can_manage_grants=principal.can(GRANTS_PERMISSION),
    )


def _group(session, group_id: str):
    from src.models.identity import Group

    row = get_or_404(
        session, Group, parse_uuid(group_id, field="id"), "That group does not exist.", live=True
    )
    return row


def entry(session, group_id: str, *, principal) -> dict[str, Any]:
    """One group, with the people in it."""
    principal.require(VIEW_PERMISSION)
    row = _group(session, group_id)

    members = [
        {
            "id": str(user.id),
            "full_name": user.full_name,
            # From `core/utils/naming`, not computed in the browser: that function
            # exists because the rule was written twice and the two copies
            # disagreed about middle names, so one person had two avatars.
            "initials": initials(user.full_name),
            "email": user.email,
            "username": user.username,
            "avatar_url": user.avatar_url,
            "status": user.status,
            "role_code": user.role.code if user.role else None,
            "job_title": user.job_title,
        }
        for user in sorted(
            (user for user in row.members if user.deleted_at is None),
            key=lambda user: user.full_name or "",
        )[:MAX_MEMBERS]
    ]
    return {
        **summarise(row, members=len(members)),
        "members": members,
        "member_overflow": max(0, len([u for u in row.members if u.deleted_at is None]) - MAX_MEMBERS),
    }
