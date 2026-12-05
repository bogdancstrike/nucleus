"""Who may impersonate whom — the rule both the header and the start endpoint apply."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select

from src.core.auth.principal import Principal
from src.core.auth.roles import DEFAULT_ROLE_CODE
from src.core.errors import ForbiddenError
from src.core.auth.users import permissions_for

IMPERSONATE_PERMISSION = "users.impersonate"


def _may_impersonate(session, principal, user) -> tuple[bool, str]:
    """Whether `principal` may act as `user`, and why not when they may not.

    The rank check is the one that matters. Acting as somebody with *more*
    access than you have is privilege escalation wearing a costume: it would
    let a manager reach the administration area through a feature built for
    support. Ranks come from the same `roles` table the permission matrix
    edits, so raising a role's rank raises who may not be impersonated.
    """
    if not principal.can(IMPERSONATE_PERMISSION):
        return False, "You do not have permission to impersonate."
    if user.id == principal.user_id:
        return False, "You are already signed in as yourself."
    if user.status != "ACTIVE":
        return False, f"That account is {user.status.lower()}."

    own_rank = _role_rank(session, principal.role_code)
    target_rank = user.role.rank if user.role else 0
    if own_rank is not None and target_rank > own_rank:
        return False, "You cannot act as somebody with more access than you have."
    return True, ""


def _role_rank(session, code: str | None) -> int | None:
    """The rank of a role, or None when it is not in the table."""
    if not code:
        return None
    from src.models.identity import Role

    row = session.scalars(select(Role).where(Role.code == code)).first()
    return row.rank if row else None


def impersonate(admin: Principal, target: str) -> Principal:
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload

    from src.core.db import session_scope
    from src.core.errors import NotFoundError
    from src.models.identity import User

    with session_scope() as session:
        try:
            clause = User.id == UUID(target)
        except (TypeError, ValueError):
            clause = User.email == str(target).lower()
        user = session.scalars(
            select(User).options(selectinload(User.groups), selectinload(User.role)).where(clause)
        ).first()
        if user is None or user.deleted_at is not None:
            raise NotFoundError("The user to impersonate does not exist.")
        # The same checks `/admin/users/<id>/impersonate` makes before the UI
        # starts: the header is only the transport, and without them every
        # header-carrying request skipped the rank and status rules.
        from src.core.errors import ForbiddenError
        from src.core.auth.impersonation import _may_impersonate

        allowed, reason = _may_impersonate(session, admin, user)
        if not allowed:
            raise ForbiddenError(reason, details={"user_id": str(user.id)})
        role_code = user.role.code if user.role else DEFAULT_ROLE_CODE
        return Principal(
            user_id=user.id,
            subject=user.external_id or "",
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            role_code=role_code,
            permissions=frozenset(permissions_for(session, user, role_code)),
            organization_id=user.organization_id,
            department_id=user.department_id,
            session_id=admin.session_id,
            impersonator_id=admin.user_id,
            impersonator_label=admin.full_name,
            groups=tuple(group.name for group in user.groups),
        )
