"""What a public widget answers, asked as the dashboard's owner."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.http.errors import ApiError, NotFoundError
from src.services.analytics.dashboard_links.link_state import READ_ONLY, VIEW_LIMIT
from src.services.analytics.dashboard_links.link_fields import _status
from src.services.analytics.dashboard_links.rate_limits import _limit


def _live_link(session, token: str):
    from src.models.records_analytics import DashboardLink

    if not token or len(token) > 64:
        raise NotFoundError("This link does not exist.")
    row = session.scalars(select(DashboardLink).where(DashboardLink.token == token)).first()
    if row is None or (row.dashboard is None or row.dashboard.deleted_at is not None):
        raise NotFoundError("This link does not exist.")
    status = _status(row)
    if status == "REVOKED":
        raise _gone("This link has been revoked by its owner.", "revoked")
    if status == "EXPIRED":
        raise _gone("This link has expired.", "expired")
    return row


class _Gone(ApiError):
    code = "link_unavailable"
    status_code = 410


def _gone(message: str, reason: str) -> ApiError:
    return _Gone(message, details={"reason": reason})


def meta(session, token: str, *, client: str) -> dict[str, Any]:
    """What the page needs before it asks for data: does it need a password?"""
    _limit(f"view:{token}:{client}", limit=VIEW_LIMIT, window=60)
    row = _live_link(session, token)
    return {
        "name": row.dashboard.name,
        "has_password": bool(row.password_hash),
        "allow_embed": bool(row.allow_embed),
        "expires_at": row.expires_at.isoformat() if row.expires_at else None,
    }


def _owner_principal(session, owner_id):
    from sqlalchemy.orm import selectinload

    from src.core.auth import DEFAULT_ROLE_CODE, Principal
    from src.core.auth.users import permissions_for
    from src.models.identity import User

    user = session.scalars(
        select(User).options(selectinload(User.groups), selectinload(User.role)).where(User.id == owner_id)
    ).first()
    if user is None or user.deleted_at is not None or user.status != "ACTIVE":
        # A suspended owner's links stop with them: the link answers with the
        # owner's access, and a suspended account has none.
        raise _gone("The owner of this dashboard no longer has an account.", "owner_gone")
    role_code = user.role.code if user.role else DEFAULT_ROLE_CODE
    permissions = permissions_for(session, user, role_code) & READ_ONLY
    return Principal(
        user_id=user.id, subject=user.external_id or "", email=user.email, username=user.username,
        full_name=user.full_name, role_code=role_code, permissions=frozenset(permissions),
        organization_id=user.organization_id, department_id=user.department_id,
    )
