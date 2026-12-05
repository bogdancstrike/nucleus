"""Resolving who an administrator is about to impersonate, and whether they may."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.http.errors import ConflictError
from src.services.people.users.impersonation import IMPERSONATE_PERMISSION, _may_impersonate
from src.services.people.users.serializers import _load


def impersonation_target(session, user_id: Any, *, principal) -> dict[str, Any]:
    """Check that this person may be impersonated, and say who they are.

    The header in `core/auth` is the transport; this is the authorization.
    Answering it here — before a single impersonated request is made — is what
    lets the UI refuse in words rather than have every subsequent call fail.
    """
    principal.require(IMPERSONATE_PERMISSION)
    user = _load(session, user_id)

    allowed, reason = _may_impersonate(session, principal, user)
    if not allowed:
        raise ConflictError(reason, details={"user_id": str(user.id)})

    # Recorded when it *starts*, not only on each action taken: the fact that
    # an administrator viewed the platform as somebody else is itself the
    # event worth having (§12, §21).
    audit.record(
        session,
        action="IMPERSONATE",
        resource_type="user",
        resource_id=user.id,
        resource_label=user.full_name,
        principal=principal,
        after={"impersonating": user.username},
        message=f"started acting as {user.full_name}",
    )
    return {
        "id": str(user.id),
        "username": user.username,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role.code if user.role else None,
        "started_by": principal.full_name,
    }
