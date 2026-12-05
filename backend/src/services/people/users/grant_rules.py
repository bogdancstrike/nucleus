"""Nobody hands out more than they hold: rank and grant checks for user changes."""

from __future__ import annotations

from src.core.http.errors import ForbiddenError
from src.services.people.users.impersonation import _role_rank


#: Granting what a role or group carries beyond your own access.
GRANTS_PERMISSION = "roles.manage"


def _outranks(session, principal, user) -> None:
    """Refuse to change somebody ranked above the caller.

    `users.manage` is a manager's permission, and without this it reached the
    administrators too: a manager could suspend the only administrator (who is
    then refused at sign-in) or demote them. Same rule as impersonation.
    """
    own = _role_rank(session, principal.role_code)
    target = user.role.rank if user.role else 0
    if own is not None and target > own:
        raise ForbiddenError(
            "You cannot change somebody with more access than you have.",
            details={"user_id": str(user.id)},
        )


def require_may_grant(principal, permissions, *, what: str) -> None:
    """Refuse to hand somebody permissions the caller does not hold.

    Holding `roles.manage` is holding the matrix itself, so it may grant
    anything; otherwise a role or group may only be given out by somebody who
    already has everything it carries — the rule `api_clients` applies to
    scopes. Without it, membership of an administrator-made group was a menu
    of permissions for anybody with `users.manage`.
    """
    if principal.can(GRANTS_PERMISSION):
        return
    beyond = sorted({str(code) for code in (permissions or [])} - set(principal.permissions))
    if beyond:
        raise ForbiddenError(
            f"{what} grants permissions you do not hold.",
            details={"beyond": beyond},
        )
