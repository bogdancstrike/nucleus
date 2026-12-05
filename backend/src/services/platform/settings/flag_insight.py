"""A flag's history and a preview of who a change would affect."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.services.platform.settings.flag_list import _flag_row
from src.services.platform.settings.system_settings import FLAGS_PERMISSION
from src.core.utils.cleaners import string_of


def flag_history(session, key: Any, args, *, principal) -> dict[str, Any]:
    """Every recorded change to one flag, newest first — who, when, from what to what."""
    from src.models.platform import AuditLog

    principal.require(FLAGS_PERMISSION)
    row = _flag_row(session, key)
    try:
        limit = max(1, min(int((args or {}).get("limit") or 50), 200))
    except (TypeError, ValueError):
        limit = 50
    entries = session.scalars(
        select(AuditLog)
        .where(AuditLog.resource_type == "feature_flag", AuditLog.resource_id == str(row.id))
        .order_by(AuditLog.occurred_at.desc())
        .limit(limit)
    ).all()
    return {
        "key": row.key,
        "items": [
            {
                "id": str(entry.id),
                "at": iso(entry.occurred_at),
                "actor": entry.actor_label,
                "actor_id": str(entry.actor_id) if entry.actor_id else None,
                "message": entry.message,
                "before": entry.state_before,
                "after": entry.state_after,
                "changed_fields": list(entry.changed_fields or []),
            }
            for entry in entries
        ],
    }


def preview(session, args, *, principal) -> dict[str, Any]:
    """What a role (optionally one person, group or organization) would see.

    Evaluated with the same rule `/api/me` uses, against a stand-in reader.
    Percentage rollouts depend on *who* the person is, so without one they are
    reported in `depends_on_person` rather than guessed.
    """
    from types import SimpleNamespace

    from src.core.runtime import features
    from src.models.identity import Role, User

    principal.require(FLAGS_PERMISSION)
    data = args or {}
    role_code = string_of(data.get("role"), field="role").strip().upper() or None
    user_id = None
    organization_id = string_of(data.get("organization_id"), field="organization_id").strip() or None
    groups = tuple(item for item in string_of(data.get("group"), field="group").split(",") if item.strip())
    if data.get("user_id"):
        user = get_or_404(
            session,
            User,
            parse_uuid(data["user_id"], field="user_id"),
            "That person does not exist.",
        )
        user_id = user.id
        organization_id = organization_id or (str(user.organization_id) if user.organization_id else None)
        if role_code is None and user.role_id:
            role = session.get(Role, user.role_id)
            role_code = role.code if role else None
        groups = groups + tuple(group.name for group in user.groups)
    if role_code is None:
        raise ValidationError("Preview needs a role or a person.")
    reader = SimpleNamespace(
        user_id=user_id, role_code=role_code, groups=groups, organization_id=organization_id
    )
    states = features.snapshot()
    resolved = features.enabled_map(reader, states)
    depends = sorted(
        key for key, state in states.items()
        if user_id is None and state.enabled and 0 < state.rollout_percentage < 100
        and not resolved.get(key)
    )
    return {
        "role": role_code,
        "user_id": str(user_id) if user_id else None,
        "features": resolved,
        "off": sorted(key for key, value in resolved.items() if not value),
        "depends_on_person": depends,
    }
