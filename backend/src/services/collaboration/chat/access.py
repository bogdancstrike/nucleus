"""Channels, membership, and who may read or write."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.http.errors import ConflictError, ForbiddenError, NotFoundError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404

RESOURCE = "chat_channel"


USE = "chat.use"


VISIBILITIES = ("PUBLIC", "PRIVATE")


def _channel(session, channel_id: Any):
    from src.models.collaboration.chat import ChatChannel

    row = get_or_404(
        session,
        ChatChannel,
        parse_uuid(channel_id, field="channel_id"),
        "That conversation does not exist.",
    )
    return row


def _member(row, user_id) -> Any | None:
    return next((member for member in row.members if member.user_id == user_id), None)


def authorise_read(session, channel_id: Any, principal) -> None:
    principal.require(USE)
    row = _channel(session, channel_id)
    if row.visibility == "PUBLIC" and row.kind == "CHANNEL":
        return
    if _member(row, principal.user_id) is None:
        raise NotFoundError("That conversation does not exist.")


def authorise_write(session, channel_id: Any, principal) -> None:
    from src.models.collaboration.chat import ChatMember

    row = _channel(session, channel_id)
    if row.archived_at is not None:
        raise ConflictError("This channel is archived; nothing more can be said in it.")
    if _member(row, principal.user_id) is not None:
        return
    if row.visibility == "PUBLIC" and row.kind == "CHANNEL":
        row.members.append(ChatMember(user_id=principal.user_id, role="MEMBER"))
        session.flush()
        return
    raise ForbiddenError("Only members can write in this conversation.")


def label(session, channel_id: Any) -> str:
    from src.models.collaboration.chat import ChatChannel

    row = session.get(ChatChannel, channel_id)
    if row is None:
        return str(channel_id)
    return row.name if row.kind == "CHANNEL" else "a direct message"


def readers(session, channel_id: Any) -> set[str] | None:
    """Who may read this conversation: None when anybody may (a public channel)."""
    from src.models.collaboration.chat import ChatChannel

    row = session.get(ChatChannel, channel_id)
    if row is not None and row.visibility == "PUBLIC" and row.kind == "CHANNEL":
        return None
    return set(audience(session, channel_id))


def audience(session, channel_id: Any) -> list[str]:
    from src.models.collaboration.chat import ChatMember

    return [
        str(user_id)
        for user_id in session.scalars(
            select(ChatMember.user_id).where(ChatMember.channel_id == channel_id)
        ).all()
    ]
