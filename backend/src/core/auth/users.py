"""The local user a token maps to: sync, permissions, impersonation."""

from __future__ import annotations

from typing import Any

from src.core.auth.principal import Principal, role_from_claims
from src.core.auth.roles import ROLE_DEFAULTS
from src.core.auth.sessions import touch_session
from src.core.auth.provisioning import sync_user


def principal_from_claims(claims: dict[str, Any]) -> Principal:
    from src.core.data.db import session_scope

    subject = str(claims.get("sub") or "")
    email = str(claims.get("email") or f"{claims.get('preferred_username', subject)}@example.local")
    username = str(claims.get("preferred_username") or email.split("@")[0])
    full_name = str(claims.get("name") or username.replace(".", " ").title())
    role_code = role_from_claims(claims)
    realm_roles = tuple((claims.get("realm_access") or {}).get("roles") or [])

    with session_scope() as session:
        user = sync_user(
            session,
            subject=subject,
            email=email,
            username=username,
            full_name=full_name,
            role_code=role_code,
        )
        permissions = permissions_for(session, user, role_code)
        # Refused here, before a single permission is consulted: a signed-out
        # session must not be able to *read* either. See `touch_session`.
        touch_session(session, user, claims)
        return Principal(
            user_id=user.id,
            subject=subject,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            role_code=role_code,
            permissions=frozenset(permissions),
            realm_roles=realm_roles,
            organization_id=user.organization_id,
            department_id=user.department_id,
            session_id=str(claims.get("sid") or ""),
            groups=tuple(group.name for group in user.groups),
        )


def permissions_for(session, user, role_code: str) -> set[str]:
    """Permissions come from the *database*, not the token, so a change made on
    the roles screen applies on the caller's very next request."""
    from sqlalchemy import select

    from src.models.identity import Role

    # The user's own role is already loaded (`sync_user` selects it in); a
    # second query is only needed when the token names a different role.
    role = user.role if user.role is not None and user.role.code == role_code else None
    if role is None:
        role = session.scalars(select(Role).where(Role.code == role_code)).first()
    permissions = set(role.permissions or []) if role else set()
    if not permissions:
        # The roles table has not been seeded yet (fresh database, first call).
        permissions = set(ROLE_DEFAULTS.get(role_code, {}).get("permissions", []))
    for group in user.groups:
        permissions.update(group.permissions or [])
    return permissions
