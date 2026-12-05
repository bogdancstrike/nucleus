"""One user's page: profile, groups and the access they hold, and through what."""

from __future__ import annotations

from typing import Any

from src.core.auth import PERMISSION_LABELS
from src.services.people.users.impersonation import _may_impersonate
from src.services.people.users.serializers import _load, _named, _sessions, _sign_ins, summarise
from src.services.people.users.directory_view import MANAGE_PERMISSION, VIEW_PERMISSION


def access_of(user) -> dict[str, Any]:
    """The permissions a person actually has, and how they got them.

    Extracted because two screens need the same answer for different reasons:
    an administrator asks it of *somebody else* on `/admin/users/:id`, and a
    reader asks it of themselves on `/profile` — "why can I not export?" is
    the commonest support question there is, and until `/profile` existed the
    only place that answered it was a page the asker cannot open.

    Role *plus* groups, because that is what the API enforces. A screen showing
    only the role cannot explain why this person can cancel a job.
    """
    role_permissions = set(user.role.permissions or []) if user.role else set()
    group_permissions: dict[str, list[str]] = {
        group.name: sorted(group.permissions or []) for group in user.groups
    }
    effective = set(role_permissions)
    for permissions in group_permissions.values():
        effective.update(permissions)

    return {
        "role_permissions": sorted(role_permissions),
        "group_permissions": group_permissions,
        "effective": sorted(effective),
        "effective_labels": [PERMISSION_LABELS.get(p, p) for p in sorted(effective)],
        # Granted by a group and not by the role: the surprising half.
        "from_groups_only": sorted(effective - role_permissions),
    }


def groups_of(user) -> list[dict[str, Any]]:
    """The groups a person belongs to, with what each one grants."""
    return [
        {
            "id": str(group.id),
            "name": group.name,
            "kind": group.kind,
            "permissions": sorted(group.permissions or []),
        }
        for group in user.groups
    ]


def detail(session, user_id: Any, *, principal) -> dict[str, Any]:
    """One person, with the access they actually have and how they got it."""
    principal.require(VIEW_PERMISSION)
    user = _load(session, user_id)
    allowed, blocked_because = _may_impersonate(session, principal, user)
    # Where somebody signs in from — addresses, devices, failed attempts — is
    # security detail, not directory information: `users.view` is held by
    # every viewer. Shown to whoever manages accounts, and to the person.
    private = principal.can(MANAGE_PERMISSION) or user.id == principal.user_id

    return {
        **summarise(user),
        "phone": user.phone or "",
        "locale": user.locale,
        "timezone": user.timezone,
        "profile_completeness": user.profile_completeness,
        "organization": _named(user.organization),
        "department": _named(user.department),
        "manager": _named(user.manager),
        "groups": groups_of(user),
        "access": access_of(user),
        "sessions": _sessions(session, user) if private else [],
        "sign_ins": _sign_ins(session, user) if private else [],
        "can_manage": principal.can(MANAGE_PERMISSION),
        "can_impersonate": allowed,
        "impersonation_blocked_because": blocked_because,
    }
