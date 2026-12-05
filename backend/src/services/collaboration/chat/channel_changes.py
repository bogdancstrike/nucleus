"""Changing a channel: renaming, archiving and joining it."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import now
from src.core.http.errors import ConflictError, ForbiddenError
from src.services.collaboration.chat.access import (
    _channel,
    _member,
    authorise_read,
    authorise_write,
)
from src.services.collaboration.chat.channel_names import _slug, _taken, _topic
from src.services.collaboration.chat.channel_admin import _changed, _may_manage, detail
from src.core.utils.value_cleaners import flag_of


def update(session, channel_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    authorise_read(session, channel_id, principal)
    row = _channel(session, channel_id)
    if not _may_manage(row, principal):
        raise ForbiddenError("Only the channel's owner can change it.")
    payload = payload or {}
    if "name" in payload:
        name = _slug(payload.get("name"))
        if _taken(session, name, except_id=row.id):
            raise ConflictError(f"There is already a channel called #{name}.", details={"field": "name"})
        row.name = name
    if "topic" in payload:
        row.topic = _topic(payload.get("topic"))
    if "muted" in payload:
        membership = _member(row, principal.user_id)
        if membership is not None:
            membership.muted = flag_of(payload.get("muted"), field="muted")
    session.flush()
    _changed(session, row)
    return detail(session, row.id, principal=principal)


def archive(session, channel_id: Any, *, principal) -> dict[str, Any]:
    authorise_read(session, channel_id, principal)
    row = _channel(session, channel_id)
    if not _may_manage(row, principal):
        raise ForbiddenError("Only the channel's owner can archive it.")
    row.archived_at = now()
    session.flush()
    _changed(session, row)
    return {"archived": True, "id": str(row.id)}


def join(session, channel_id: Any, *, principal) -> dict[str, Any]:
    authorise_read(session, channel_id, principal)
    authorise_write(session, channel_id, principal)
    row = _channel(session, channel_id)
    _changed(session, row)
    return detail(session, channel_id, principal=principal)
