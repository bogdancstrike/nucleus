"""The three sharing scopes and what a share row grants."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ForbiddenError, ValidationError


#: The three states, in the order they widen.
SCOPES = frozenset({"PRIVATE", "SHARED", "PUBLIC"})


#: What a share row grants. Never anything else: a share that could grant edit
#: would make "only the owner writes" a claim rather than a property.
VIEW = "VIEW"


MAX_MEMBERS = 100  # an audience larger than this is what `PUBLIC` is for


SHARE_PERMISSION = "searches.share"  # giving somebody else access to a thing of yours


def require_owner(row: Any, principal, *, kind: str) -> None:
    """Refuse a write by anybody but the owner, in the same words everywhere."""
    if row.owner_id != principal.user_id:
        raise ForbiddenError(
            f"Only the owner may change this {kind}.",
            details={"owner_id": str(row.owner_id), "id": str(row.id)},
        )


def scope_of(value: Any, *, current: str = "PRIVATE", principal=None,
             share_permission: str = "") -> str:
    """Validate a requested visibility, and who is allowed to request it.

    Sharing is its own permission because "I keep my own" and "I decide what
    other people see" are different privileges — and the refusal has to arrive
    in the form rather than as a 403 after somebody has typed a name.
    """
    scope = str(value or current).strip().upper()
    if scope not in SCOPES:
        raise ValidationError(
            "Unknown visibility.", details={"scope": scope, "allowed": sorted(SCOPES)},
        )
    if scope != "PRIVATE" and share_permission and principal is not None:
        principal.require(share_permission)
    return scope
