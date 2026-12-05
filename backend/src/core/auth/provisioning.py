"""Creating or updating the platform's user from a verified token."""

from __future__ import annotations

from src.config import Config
from src.core.auth.sessions import SESSION_TOUCH_SECONDS
from src.core.http.errors import ForbiddenError


def sync_user(session, *, subject: str, email: str, username: str, full_name: str, role_code: str):
    """Find (or create) the local profile behind a realm identity.

    Matching is by external subject first, then by email — which is what lets
    the seeded demo users (`admin@…`, `user@…`) adopt their Keycloak identity
    on first sign-in instead of spawning a duplicate profile beside them.
    """
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload

    from src.core.utils.clock import now
    from src.models.identity import Role, User

    def _load(clause):
        return session.scalars(
            select(User).options(selectinload(User.groups), selectinload(User.role)).where(clause)
        ).first()

    user = _load(User.external_id == subject) if subject else None
    if user is None:
        user = _load(User.email == email.lower())
    if user is None:
        user = _load(User.username == username)

    if user is None:
        if not Config.AUTO_PROVISION_USERS:
            raise ForbiddenError("No platform profile exists for this account.")
        role = session.scalars(select(Role).where(Role.code == role_code)).first()
        user = User(
            external_id=subject,
            email=email.lower(),
            username=username,
            full_name=full_name,
            first_name=full_name.split(" ")[0],
            last_name=" ".join(full_name.split(" ")[1:]) or None,
            status="ACTIVE",
            role_id=role.id if role else None,
            profile_completeness=60,
        )
        session.add(user)
        session.flush()
    else:
        if subject and user.external_id != subject:
            user.external_id = subject
        if user.status != "ACTIVE":
            raise ForbiddenError(
                f"This account is {user.status.lower()}.", details={"status": user.status}
            )
        # Keep the local row aligned with the realm on every sign-in; the realm
        # is the authority for name and email.
        user.full_name = full_name or user.full_name
        user.email = email.lower() or user.email

    # At most once a minute, like the session's `last_seen_at`. Writing it on
    # every request made each authenticated call an UPDATE of the caller's
    # own `users` row; under load every request of one person queued on that
    # row's lock, and the 1000-user load test stalled behind it
    # (docs/testing/performance.md).
    moment = now()
    if user.last_login_at is None or (moment - user.last_login_at).total_seconds() > SESSION_TOUCH_SECONDS:
        user.last_login_at = moment
    return user
