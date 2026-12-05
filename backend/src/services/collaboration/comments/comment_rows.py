"""A comment as the thread shows it: author, body, reactions, attachments."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import iso
from src.models.content import Comment


def _serialize(
    row: Comment,
    principal,
    *,
    replies: dict[str, tuple[int, Any]] | None = None,
    names: dict[str, str] | None = None,
) -> dict[str, Any]:
    reply_count, last_reply_at = (replies or {}).get(str(row.id), (0, None))
    me_id = str(principal.user_id)
    return {
        "id": str(row.id),
        "resource_type": row.resource_type,
        "resource_id": row.resource_id,
        "parent_id": str(row.parent_id) if row.parent_id else None,
        "body": row.body,
        "author": {
            "id": str(row.author_id) if row.author_id else "",
            "name": row.author.full_name if row.author else "Former user",
            "avatar_url": row.author.avatar_url if row.author else None,
            "job_title": row.author.job_title if row.author else None,
        },
        "mentions": list(row.mentions or []),
        "reactions": [
            {
                "emoji": emoji,
                "count": len(people),
                "mine": me_id in people,
                "people": [(names or {}).get(person, "Somebody") for person in people][:12],
            }
            for emoji, people in (row.reactions or {}).items()
            if people
        ],
        "attachments": list(row.attachments or []),
        "reply_count": reply_count,
        "last_reply_at": iso(last_reply_at),
        "is_internal": row.is_internal,
        "is_pinned": row.is_pinned,
        "edited_at": iso(row.edited_at),
        "created_at": iso(row.created_at),
        # Whether *this* reader may change it, so the page shows the control
        # rather than discovering the refusal after somebody has typed (§76).
        "can_edit": row.author_id == principal.user_id,
    }
