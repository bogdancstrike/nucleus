"""Starring and unstarring a record, within the limit."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.http.errors import ConflictError
from src.models.personal import Favorite
from src.services.records.favorites.favorite_state import MAX_FAVORITES


def set_favorite(
    session,
    principal,
    *,
    resource_type: str,
    resource_id: Any,
    label: str,
    url: str,
    icon: str = "",
    wanted: bool,
) -> bool:
    """Star or unstar one thing. Returns whether it is starred afterwards.

    Idempotent in both directions, because a star is a toggle somebody
    double-clicks. The label and url are stored rather than derived: a
    bookmark has to keep working when a record is renamed *and* when a route's
    shape changes for new records only, which is what the model's own comment
    says.
    """
    if principal is None or not getattr(principal, "user_id", None):
        return False

    existing = session.scalar(
        select(Favorite).where(
            Favorite.user_id == principal.user_id,
            Favorite.resource_type == resource_type,
            Favorite.resource_id == str(resource_id),
        )
    )

    if not wanted:
        if existing is not None:
            session.delete(existing)
            session.flush()
        return False

    if existing is not None:
        # Kept fresh on a re-star: a report renamed since it was bookmarked
        # should show its current name.
        existing.label = label[:240] or existing.label
        existing.url = url[:500] or existing.url
        if icon:
            existing.icon = icon
        return True

    _refuse_if_full(session, principal)
    session.add(
        Favorite(
            user_id=principal.user_id,
            resource_type=resource_type,
            resource_id=str(resource_id),
            label=label[:240] or resource_type,
            url=url[:500],
            icon=icon or None,
            position=_next_position(session, principal),
        )
    )
    session.flush()
    return True


def _refuse_if_full(session, principal) -> None:
    held = (
        session.scalar(
            select(func.count())
            .select_from(Favorite)
            .where(Favorite.user_id == principal.user_id)
        )
        or 0
    )
    if held >= MAX_FAVORITES:
        raise ConflictError(
            f"You have {held} favourites, which is the limit. Remove one first.",
            details={"held": held, "maximum": MAX_FAVORITES},
        )


def _next_position(session, principal) -> int:
    """The end of the list. New bookmarks do not jump the arrangement."""
    highest = session.scalar(
        select(func.max(Favorite.position)).where(Favorite.user_id == principal.user_id)
    )
    return int(highest or 0) + 1
