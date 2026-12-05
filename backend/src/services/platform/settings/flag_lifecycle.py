"""Creating and removing flags, their history, and a targeting preview."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError, ValidationError
from src.models.platform import FeatureFlag
from src.services.platform.settings.flag_list import _flag_row
from src.services.platform.settings.flag_rows import _flag, _flag_state
from src.services.platform.settings.system_settings import FLAGS_PERMISSION, MAX_KEY
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


def create_flag(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """A flag of this installation's own, off by default.

    Off, always: a flag that arrived enabled would ship whatever it guards at
    the moment it was created, which is the opposite of what a flag is for.
    """
    principal.require(FLAGS_PERMISSION)
    data = payload if isinstance(payload, dict) else {}

    key = string_of(data.get("key"), field="key").strip().lower().replace(" ", "-")
    if not key or len(key) > MAX_KEY:
        raise ValidationError(f"A flag needs a key of 1 to {MAX_KEY} characters.")
    if session.scalar(select(FeatureFlag.id).where(FeatureFlag.key == key)) is not None:
        raise ConflictError("A flag with that key already exists.", details={"key": key})

    name = string_of(data.get("name"), field="name").strip()
    if not name:
        raise ValidationError("A flag needs a name.")

    row = FeatureFlag(
        key=key,
        name=name[:160],
        description=string_of(data.get("description"), field="description").strip()[:2000] or None,
        enabled=False,
        environment=(string_of(data.get("environment"), field="environment") or "production")[:24],
        stage=(string_of(data.get("stage"), field="stage") or "BETA").upper()[:24],
        rollout_percentage=0,
        owner_id=getattr(principal, "user_id", None),
        updated_by_id=getattr(principal, "user_id", None),
        experimental=flag_of(data.get("experimental"), field="experimental", default=True),
    )
    session.add(row)
    session.flush()
    audit.record(
        session,
        action="FLAG_CHANGE",
        resource_type="feature_flag",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        after=_flag_state(row),
        message=f"created the {row.name} flag, off",
    )
    return _flag(row, principal)


def remove_flag(session, key: Any, *, principal) -> dict[str, Any]:
    """Delete a flag.

    Refused while it is *on*: removing a flag that something is reading turns
    a guarded feature into an unguarded one, and the person who deletes it is
    rarely the person who finds out. Turn it off, watch, then remove it.
    """
    principal.require(FLAGS_PERMISSION)
    row = _flag_row(session, key)
    if row.enabled:
        raise ConflictError(
            f"{row.name} is on. Turn it off first — deleting a live flag ships "
            "whatever it guards to everybody.",
            details={"key": row.key},
        )

    audit.record(
        session,
        action="FLAG_CHANGE",
        resource_type="feature_flag",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        before=_flag_state(row),
        message=f"deleted the {row.name} flag",
    )
    session.delete(row)
    session.flush()
    return {"deleted": True, "key": row.key}
