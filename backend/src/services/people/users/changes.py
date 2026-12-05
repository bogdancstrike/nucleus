"""Changing a user, and who may impersonate whom."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import found_or_404
from src.services.people.users.directory_view import MANAGE_PERMISSION, STATUSES
from src.services.people.users.user_detail import detail
from src.services.people.users.impersonation import _role_rank
from src.services.people.users.serializers import _load, _state
from src.services.people.users.grant_rules import _outranks, require_may_grant
from src.core.utils.cleaners import string_of


def update(session, user_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Change a person's role, status or groups. Audited (§21)."""
    principal.require(MANAGE_PERMISSION)
    if not isinstance(payload, dict):
        raise ValidationError("The user must be a JSON object.")

    from src.models.identity import Group, Role

    user = _load(session, user_id)
    _outranks(session, principal, user)
    before = _state(user)
    changed = False

    if "status" in payload:
        status = string_of(payload["status"], field="status").strip().upper()
        if status not in STATUSES:
            raise ValidationError(
                "Unknown account status.",
                details={"status": status, "allowed": list(STATUSES)},
            )
        if status != "ACTIVE" and user.id == principal.user_id:
            # Suspending yourself ends your own session on the next request,
            # and the screen that would undo it is behind that session.
            raise ConflictError(
                "You cannot suspend your own account.",
                details={"user_id": str(user.id)},
            )
        if status != user.status:
            user.status = status
            changed = True

    if "role_code" in payload:
        code = string_of(payload["role_code"], field="role_code").strip()
        role = found_or_404(
            session.scalars(select(Role).where(Role.code == code)).first(),
            "That role does not exist.",
            details={"role_code": code},
        )
        if user.id == principal.user_id and role.code != (user.role.code if user.role else ""):
            raise ConflictError(
                "You cannot change your own role. Ask another administrator.",
                details={"user_id": str(user.id)},
            )
        if user.role_id != role.id:
            own = _role_rank(session, principal.role_code)
            if own is not None and (role.rank or 0) > own:
                raise ForbiddenError(
                    "You cannot give somebody a role above your own.",
                    details={"role_code": role.code},
                )
            require_may_grant(principal, role.permissions, what=f"The {role.name} role")
            user.role_id = role.id
            user.role = role
            changed = True

    if "group_ids" in payload:
        raw = payload["group_ids"]
        if not isinstance(raw, (list, tuple)):
            raise ValidationError("group_ids must be an array of ids")
        wanted = [parse_uuid(value, field="group_ids") for value in raw]
        groups = session.scalars(
            select(Group).where(Group.id.in_(wanted), Group.deleted_at.is_(None))
        ).unique().all() if wanted else []
        missing = sorted({str(value) for value in wanted} - {str(g.id) for g in groups})
        if missing:
            raise NotFoundError("Unknown group.", details={"group_ids": missing})
        current = {g.id: g for g in user.groups}
        if {g.id for g in groups} != set(current):
            changing = [g for g in groups if g.id not in current] + [
                g for gid, g in current.items() if gid not in {g.id for g in groups}
            ]
            for group in changing:
                require_may_grant(principal, group.permissions, what=f"The group {group.name}")
            user.groups = list(groups)
            changed = True

    if changed:
        audit.record(
            session,
            action="PERMISSION_CHANGE" if "role_code" in payload or "group_ids" in payload
            else "STATUS_CHANGE",
            resource_type="user",
            resource_id=user.id,
            resource_label=user.full_name,
            principal=principal,
            before=before,
            after=_state(user),
            message=f"updated {user.full_name}",
        )
        session.flush()

    return detail(session, user.id, principal=principal)
