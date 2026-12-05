"""Seeding comment threads on records."""

from __future__ import annotations

import random

from sqlalchemy import func, select


def seed_threads(session, personas) -> int:
    """Reactions on seeded record conversations, so a thread looks lived in."""
    from src.models.content import Comment

    rng = random.Random(4711)
    people = [str(person.id) for person in personas.values()]
    if not people:
        return 0
    already = session.scalar(
        select(func.count()).select_from(Comment)
        .where(Comment.resource_type.in_(("ticket", "task", "project", "customer")),
               func.jsonb_typeof(Comment.reactions) == "object")
    )
    if already:
        return 0
    rows = session.scalars(
        select(Comment)
        .where(Comment.resource_type.in_(("ticket", "task", "project", "customer")),
               Comment.deleted_at.is_(None),
               func.coalesce(func.jsonb_typeof(Comment.reactions), "null") == "null")
        .order_by(Comment.created_at.desc())
        .limit(120)
    ).all()
    touched = 0
    for row in rows:
        if rng.random() < 0.45:
            continue
        emoji = rng.choice(("👍", "👀", "✅", "🙏", "🎉"))
        row.reactions = {emoji: rng.sample(people, rng.randint(1, min(3, len(people))))}
        touched += 1
    session.flush()
    return touched
