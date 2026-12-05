"""A channel's name, topic and members as typed: slugs, topics and user lists."""

from __future__ import annotations

import re
from typing import Any
from uuid import UUID

from sqlalchemy import func, select

from src.core.http.errors import NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid


MAX_NAME = 80


MAX_TOPIC = 240


_NAME = re.compile(r"[^a-z0-9\-_]+")


def _slug(raw: Any) -> str:
    name = _NAME.sub("-", str(raw or "").strip().lower().lstrip("#")).strip("-")
    name = re.sub(r"-{2,}", "-", name)
    if not name:
        raise ValidationError("A channel needs a name.", details={"field": "name"})
    if len(name) > MAX_NAME:
        raise ValidationError(f"A channel name is at most {MAX_NAME} characters.", details={"field": "name"})
    return name


def _topic(raw: Any) -> str | None:
    topic = str(raw or "").strip()
    if len(topic) > MAX_TOPIC:
        raise ValidationError(f"A topic is at most {MAX_TOPIC} characters.", details={"field": "topic"})
    return topic or None


def _users(session, raw: Any) -> list[UUID]:
    from src.models.identity import User

    if raw in (None, ""):
        return []
    if not isinstance(raw, list):
        raise ValidationError("member_ids must be a list.", details={"field": "member_ids"})
    ids = {parse_uuid(item, field="member_ids") for item in raw}
    found = set(
        session.scalars(
            select(User.id).where(User.id.in_(ids), User.deleted_at.is_(None))
        ).all()
    )
    missing = [str(item) for item in ids - found]
    if missing:
        raise NotFoundError("Somebody to add does not exist.", details={"member_ids": missing})
    return sorted(found, key=str)


def _taken(session, name: str, *, except_id=None) -> bool:
    from src.models.collaboration.chat import ChatChannel

    clauses = [ChatChannel.kind == "CHANNEL", ChatChannel.archived_at.is_(None),
               func.lower(ChatChannel.name) == name]
    if except_id is not None:
        clauses.append(ChatChannel.id != except_id)
    return session.scalar(select(func.count()).select_from(ChatChannel).where(*clauses)) > 0
