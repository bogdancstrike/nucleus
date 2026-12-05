"""The favourites page: list, add, remove, arrange."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.utils.clock import iso
from src.core.http.errors import NotFoundError
from src.core.utils.pagination import parse_uuid
from src.models.personal import Favorite
from src.services.records.favorites.favorite_state import MAX_FAVORITES, bookmarkable


def _serialise(row) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "resource_type": row.resource_type,
        "resource_id": row.resource_id,
        "label": row.label,
        # Stored, so it survives a record being renamed and a route changing
        # shape for new records only.
        "url": row.url,
        "icon": row.icon,
        "position": row.position,
        "added_at": iso(row.created_at),
    }


def listing(session, *, principal) -> dict[str, Any]:
    """Every bookmark, in the order this person arranged them."""
    rows = session.scalars(
        select(Favorite)
        .where(Favorite.user_id == principal.user_id)
        .order_by(Favorite.position.asc(), Favorite.created_at.asc())
    ).all()

    listed = [_serialise(row) for row in rows]
    # Counted per type so the page can group them, and derived here rather
    # than in the browser so the number and the rows cannot disagree (§71).
    kinds: dict[str, int] = {}
    for item in listed:
        kinds[item["resource_type"]] = kinds.get(item["resource_type"], 0) + 1

    return {
        "items": listed,
        "total": len(listed),
        "maximum": MAX_FAVORITES,
        "kinds": [{"key": key, "count": kinds[key]} for key in sorted(kinds)],
        "bookmarkable": list(bookmarkable()),
    }


def remove(session, ident: Any, *, principal) -> dict[str, Any]:
    """Unstar one thing."""
    row = session.get(Favorite, parse_uuid(ident, field="favorite id"))
    if row is None or row.user_id != principal.user_id:
        raise NotFoundError("That favourite does not exist.", details={"id": str(ident)})

    label = row.label
    resource_id = row.resource_id
    session.delete(row)
    session.flush()
    audit.record(
        session,
        action="favorite.remove",
        resource_type="favorite",
        resource_id=resource_id,
        resource_label=label,
        principal=principal,
        activity=False,
    )
    session.commit()
    return listing(session, principal=principal)
