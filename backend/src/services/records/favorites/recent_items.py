"""Recently visited records."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.utils.clock import iso
from src.models.personal import Favorite, RecentItem
from src.services.records.favorites.favorite_state import MAX_RECENTS


def recents(session, *, principal) -> dict[str, Any]:
    """What this person has looked at lately, most recent first."""
    rows = session.scalars(
        select(RecentItem)
        .where(RecentItem.user_id == principal.user_id)
        .order_by(RecentItem.visited_at.desc())
        .limit(MAX_RECENTS)
    ).all()

    starred = {
        (row.resource_type, row.resource_id)
        for row in session.scalars(
            select(Favorite).where(Favorite.user_id == principal.user_id)
        )
    }

    return {
        "items": [
            {
                "id": str(row.id),
                "resource_type": row.resource_type,
                "resource_id": row.resource_id,
                "label": row.label,
                "url": row.url,
                "icon": row.icon,
                "visited_at": iso(row.visited_at),
                # "How often" is what separates a place somebody works from
                # one they wandered into once.
                "visit_count": row.visit_count,
                # So the page can offer "star this" on a recent without a
                # second request per row.
                "is_favorite": (row.resource_type, row.resource_id) in starred,
            }
            for row in rows
        ],
        "total": len(rows),
        "kept": MAX_RECENTS,
    }


def clear_recents(session, *, principal) -> dict[str, Any]:
    """Forget what this person has looked at.

    All of it or none: a recents list is a trail, and removing one entry from
    a trail leaves a misleading one. Bookmarks are untouched, because those
    were a decision rather than a by-product.
    """
    rows = session.scalars(
        select(RecentItem).where(RecentItem.user_id == principal.user_id)
    ).all()
    for row in rows:
        session.delete(row)

    if rows:
        audit.record(
            session,
            action="recents.clear",
            resource_type="recent",
            resource_id=principal.user_id,
            resource_label=f"{len(rows)} items",
            principal=principal,
            activity=False,
        )
    session.commit()
    return {"cleared": len(rows), **recents(session, principal=principal)}
