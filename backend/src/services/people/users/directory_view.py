"""User permissions and columns, the list, access and groups, one user."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.core.utils.pagination import envelope, parse_page
from src.core.data.query import (
    Field,
    FieldSet,
    apply_filters,
    apply_sort,
    count_of,
    facets_for,
)
from src.services.people.users.impersonation import IMPERSONATE_PERMISSION
from src.services.people.users.serializers import summarise

VIEW_PERMISSION = "users.view"


MANAGE_PERMISSION = "users.manage"


#: The states a person's account can be in. Free strings are refused: a status
#: nothing renders is a status nobody can act on.
STATUSES = ("ACTIVE", "INVITED", "SUSPENDED", "DISABLED")


def _fields() -> FieldSet:
    from src.models.identity import Role, User

    return FieldSet(
        Field("full_name", User.full_name, searchable=True, label="Name"),
        Field("email", User.email, searchable=True),
        Field("username", User.username, searchable=True),
        Field("job_title", User.job_title, searchable=True, facet=True, label="Job title"),
        Field("status", User.status, kind="enum", facet=True, choices=STATUSES),
        Field("role_code", Role.code, kind="enum", facet=True, label="Role"),
        Field("mfa_enabled", User.mfa_enabled, kind="bool", label="MFA"),
        Field("last_login_at", User.last_login_at, kind="datetime", label="Last sign-in"),
        Field("login_count", User.login_count, kind="number", label="Sign-ins"),
        Field("profile_completeness", User.profile_completeness, kind="number",
              label="Profile complete"),
        Field("organization_id", User.organization_id, kind="uuid", label="Organization ID"),
        Field("department_id", User.department_id, kind="uuid", label="Department ID"),
        Field("id", User.id, kind="uuid", label="ID"),
        Field("created_at", User.created_at, kind="datetime", label="Created"),
        Field("updated_at", User.updated_at, kind="datetime", label="Updated"),
    )


DEFAULT_COLUMNS = ("full_name", "email", "role_code", "status", "last_login_at", "mfa_enabled")


def _statement():
    """Joined to `roles` so the role is filterable and sortable, not just shown.

    An outer join because a user without a role is still a user — and is
    exactly the row an administrator most wants to find.
    """
    from src.models.identity import Role, User

    return (
        select(User)
        .outerjoin(Role, User.role_id == Role.id)
        .where(User.deleted_at.is_(None))
        .options(selectinload(User.groups))
    )


def listing(session, args, *, principal) -> dict[str, Any]:
    principal.require(VIEW_PERMISSION)
    fields = _fields()
    page = parse_page(args, default_sort="full_name", default_order="asc")

    statement = apply_filters(_statement(), args, fields)
    total = count_of(session, statement)
    facets = facets_for(session, statement, fields)
    statement = apply_sort(statement, page, fields, default="full_name")
    rows = session.scalars(statement.offset(page.offset).limit(page.page_size)).unique().all()

    return envelope(
        [summarise(row) for row in rows],
        total,
        page,
        fields=fields.describe(),
        facets=facets,
        columns=list(DEFAULT_COLUMNS),
        statuses=list(STATUSES),
        can_manage=principal.can(MANAGE_PERMISSION),
        can_impersonate=principal.can(IMPERSONATE_PERMISSION),
    )
