"""Editing a role's name, description and permissions — without locking yourself out."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core import audit
from src.core.auth import ALL_PERMISSIONS
from src.core.http.errors import ConflictError, ValidationError
from src.core.data.repository import found_or_404
from src.services.people.roles.serializers import _serialize, _state
from src.services.people.roles.role_list import MANAGE_PERMISSION
from src.core.utils.cleaners import string_of


#: Permissions that may never be taken from the caller's own role.
#:
#: Removing `roles.manage` from the role you are signed in with is a change
#: that cannot be undone from inside the application: the screen that would
#: undo it is the screen you have just locked yourself out of. The database is
#: then the only way back, which is not an administration model.
SELF_LOCKOUT_GUARD = ("roles.manage", "admin.access")


#: What a name and description may be, so the matrix stays readable.
MAX_NAME = 96


MAX_DESCRIPTION = 500


def update(session, code: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Change what a role grants. Audited, in the same transaction (§21)."""
    principal.require(MANAGE_PERMISSION)
    from src.models.identity import Role, User

    if not isinstance(payload, dict):
        raise ValidationError("The role must be a JSON object.")

    role = found_or_404(
        session.scalars(select(Role).where(Role.code == str(code or ""))).first(),
        "That role does not exist.",
        details={"code": str(code or "")},
    )

    before = _state(role)
    changed = False

    if "permissions" in payload:
        granted = _clean_permissions(payload["permissions"])
        if role.code == principal.role_code:
            removed = [p for p in SELF_LOCKOUT_GUARD if p in role.permissions and p not in granted]
            if removed:
                raise ConflictError(
                    "You cannot remove your own ability to administer roles. "
                    "Ask another administrator to make this change.",
                    details={"role": role.code, "would_remove": removed},
                )
        if set(granted) != set(role.permissions or []):
            role.permissions = granted
            changed = True

    if "name" in payload:
        name = string_of(payload["name"], field="name").strip()
        if not name:
            raise ValidationError("A role needs a name.")
        if len(name) > MAX_NAME:
            raise ValidationError(f"A role name must be at most {MAX_NAME} characters.")
        if name != role.name:
            role.name = name
            changed = True

    if "description" in payload:
        description = string_of(payload["description"], field="description").strip()[:MAX_DESCRIPTION]
        if description != (role.description or ""):
            role.description = description
            changed = True

    if changed:
        # In the same transaction as the change, so a rolled-back edit cannot
        # leave an audit row claiming it happened.
        audit.record(
            session,
            action="PERMISSION_CHANGE",
            resource_type="role",
            resource_id=role.id,
            resource_label=role.name,
            principal=principal,
            before=before,
            after=_state(role),
            message=f"updated the {role.name} role",
        )
        session.flush()

    holders = session.scalar(
        select(func.count()).select_from(User).where(
            User.role_id == role.id, User.deleted_at.is_(None)
        )
    ) or 0
    return _serialize(role, int(holders), principal)


def _clean_permissions(raw: Any) -> list[str]:
    """Only permissions the code actually checks for, de-duplicated and sorted.

    Refusing an unknown one is the point: a role granting `reports.publish`
    when nothing checks for it reads on the matrix as a capability the holder
    does not have, which is the most misleading thing an access screen can do.
    """
    if not isinstance(raw, (list, tuple)):
        raise ValidationError("permissions must be an array of permission codes")
    codes = {str(item).strip() for item in raw if str(item).strip()}
    unknown = sorted(code for code in codes if code not in ALL_PERMISSIONS)
    if unknown:
        raise ValidationError(
            "Unknown permission.",
            details={"permissions": unknown, "known": sorted(ALL_PERMISSIONS)},
        )
    return sorted(codes)
