"""Unread counts per channel and the total on the badge."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import String, and_, cast, func, select

from src.services.collaboration import notifications
from src.services.collaboration.chat.access import RESOURCE


@notifications.badges.connect
def _unread_badge(session, user_id: UUID) -> dict[str, int]:
    """The Chat menu item's badge on the notification poll; 0 without the chat tables."""
    try:
        with session.begin_nested():
            return {"chat_unread": unread_total(session, user_id)}
    except Exception:  # pragma: no cover - a database without the chat tables
        return {"chat_unread": 0}


def unread_total(session, user_id: UUID) -> int:
    """The number the Chat menu item carries."""
    from src.models.collaboration.chat import ChatChannel, ChatMember

    ids = list(
        session.scalars(
            select(ChatChannel.id)
            .join(ChatMember, ChatMember.channel_id == ChatChannel.id)
            .where(ChatMember.user_id == user_id, ChatChannel.archived_at.is_(None))
        ).all()
    )
    return sum(count for count, _ in _unread(session, user_id, ids).values())


def _unread(session, user_id: UUID, ids: list[Any]) -> dict[str, tuple[int, int]]:
    """channel id → (unread lines, unread lines that mention the reader)."""
    from src.models.collaboration.chat import ChatMember, ThreadRead
    from src.models.content import Comment

    if not ids:
        return {}
    since = func.coalesce(ThreadRead.last_read_at, ChatMember.created_at)
    rows = session.execute(
        select(
            Comment.resource_id,
            func.count(),
            func.count().filter(Comment.mentions.any(str(user_id))),
        )
        .join(
            ChatMember,
            and_(cast(ChatMember.channel_id, String) == Comment.resource_id, ChatMember.user_id == user_id),
        )
        .outerjoin(
            ThreadRead,
            and_(
                ThreadRead.user_id == user_id,
                ThreadRead.resource_type == RESOURCE,
                ThreadRead.resource_id == Comment.resource_id,
            ),
        )
        .where(
            Comment.resource_type == RESOURCE,
            Comment.resource_id.in_([str(item) for item in ids]),
            Comment.deleted_at.is_(None),
            Comment.author_id != user_id,
            Comment.created_at > since,
        )
        .group_by(Comment.resource_id)
    ).all()
    return {resource_id: (int(count), int(mentions)) for resource_id, count, mentions in rows}
