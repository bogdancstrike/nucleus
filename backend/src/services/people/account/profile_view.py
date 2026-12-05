"""The signed-in person's own profile page, assembled from their account, org and preferences."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from src.core.utils.clock import iso
from src.core.http.errors import NotFoundError
from src.services.people.account.preference_checks import _named, merged_preferences
from src.services.platform import settings


def get_profile(session, principal) -> dict[str, Any]:
    """Return one consistent snapshot of the caller's local profile."""
    from src.models.identity import Role, Team, User

    user = session.scalars(
        select(User)
        .options(
            joinedload(User.organization),
            joinedload(User.department),
            joinedload(User.role),
        )
        .where(User.id == principal.user_id, User.deleted_at.is_(None))
    ).first()
    if user is None:
        raise NotFoundError("The signed-in user's platform profile no longer exists.")

    # The token names the role membership; the database row supplies its live
    # label, colour and permissions. The user's stored role may lag one request
    # behind an identity-provider change, so resolve by principal.role_code.
    role = session.scalars(select(Role).where(Role.code == principal.role_code)).first()
    team = session.get(Team, user.team_id) if user.team_id else None

    return {
        "user": {
            "id": str(user.id),
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "avatar_url": user.avatar_url,
            "initials": user.initials,
            "phone": user.phone,
            "job_title": user.job_title,
            "status": user.status,
            "locale": user.locale,
            "timezone": user.timezone,
            "joined_at": iso(user.created_at),
            "last_seen_at": iso(user.last_login_at),
            "profile_completeness": user.profile_completeness,
            "mfa_enabled": bool(user.mfa_enabled),
        },
        "role": {
            "code": principal.role_code,
            "name": role.name if role else principal.role_code.replace("_", " ").title(),
            "description": role.description if role else None,
            "color": role.color if role else "#64748b",
        },
        "organization": _named(user.organization, "slug"),
        "department": _named(user.department, "code"),
        "team": _named(team, "slug"),
        "groups": list(principal.groups),
        "permissions": sorted(principal.permissions),
        # Every feature the platform has, and whether it is on for this reader
        # — beside which permissions they hold, because the two answer the same
        # shape of question and a client that had to ask a second endpoint
        # would draw the page once without the answer and again with it (§27).
        #
        # A *map*, not a list of the enabled ones: a client holding only "what
        # is on" cannot tell a flag that is off from one that was never
        # created, so a page gated on a flag nobody has made yet vanishes.
        "features": settings.enabled_for(session, principal),
        "preferences": merged_preferences(user.preferences),
        "session": {
            "id": principal.session_id,
            "impersonating": principal.is_impersonating,
            "impersonator_id": (
                str(principal.impersonator_id) if principal.impersonator_id else None
            ),
            "impersonator_label": principal.impersonator_label or None,
        },
    }
