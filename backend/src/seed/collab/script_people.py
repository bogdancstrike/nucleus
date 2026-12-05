"""Who says what in the seeded chat script."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.seed.collab.script import PERSONAS


#: How far the admin persona has read, per channel — so the demo opens with
#: something unread and a mention waiting.
ADMIN_READ_MINUTES_AGO = {"general": 100, "engineering": 200, "support-desk": 0, "sales": 0,
                          "random": 60 * 10, "leadership": 0}


def _people(session) -> tuple[dict[str, Any], list[Any]]:
    from src.models.identity import User

    personas = {
        user.username: user
        for user in session.scalars(select(User).where(User.username.in_(PERSONAS))).all()
    }
    others = session.scalars(
        select(User)
        .where(User.username.notin_(PERSONAS), User.deleted_at.is_(None), User.status == "ACTIVE")
        .order_by(User.created_at, User.username)
        .limit(24)
    ).all()
    return personas, list(others)


def _who(key: str, personas: dict[str, Any], others: list[Any]):
    if key.startswith("p") and key[1:].isdigit():
        index = int(key[1:]) - 1
        return others[index % len(others)] if others else next(iter(personas.values()))
    return personas.get(key) or next(iter(personas.values()))


def _comment(session, *, channel_id: str, author, body: str, at, parent_id=None, reactions=None):
    from src.models.content import Comment
    from src.services.collaboration.comments import _mentioned

    row = Comment(
        resource_type="chat_channel", resource_id=channel_id, parent_id=parent_id,
        author_id=author.id, body=body, mentions=_mentioned(session, body),
        reactions=reactions or None, created_at=at, updated_at=at,
    )
    session.add(row)
    session.flush()
    return row
