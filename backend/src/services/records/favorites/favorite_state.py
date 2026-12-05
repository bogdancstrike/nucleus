"""What can be bookmarked, and setting a favourite."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.models.personal import Favorite

#: How many bookmarks one person may keep.
#:
#: A shortcut bar with two hundred things in it is not a shortcut bar. The
#: refusal names the number so somebody can tidy rather than wonder.
MAX_FAVORITES = 100


#: How many recents to keep per person, and how many the page shows.
#:
#: Recents are a by-product, so the list is trimmed rather than paged: fifty is
#: more than anybody scrolls and few enough that the table stays small.
MAX_RECENTS = 50


#: The resource types a bookmark may point at.
#:
#: Not a closed list of *strings* somebody has to remember, but the union of
#: what the platform actually addresses: the explorer's datasets plus the
#: personal objects with their own pages. Checked so a bookmark cannot be made
#: to something no route serves — a favourite that 404s is worse than no
#: favourite.
#: Spelled exactly as the services that own them spell it —
#: `saved_searches.KIND` is `saved_search`, and a bookmark typed `search`
#: would be one `favorite_ids` never found.
_EXTRA_TYPES = ("saved_search", "report", "dashboard", "board")


def bookmarkable() -> tuple[str, ...]:
    """Every resource type a bookmark may name, derived from the registry."""
    from src.services.records import explorer

    return tuple(sorted({*explorer.resources(), *_EXTRA_TYPES}))


def is_favorite_of(session, principal, *, resource_type: str, resource_id: Any) -> bool:
    """Whether this person has starred one thing.

    For a single row. A page should use `favorite_ids` instead — a lookup per
    item is how a list of twenty-five becomes twenty-six queries.
    """
    if principal is None or not getattr(principal, "user_id", None):
        return False
    return bool(
        session.scalar(
            select(Favorite.id).where(
                Favorite.user_id == principal.user_id,
                Favorite.resource_type == resource_type,
                Favorite.resource_id == str(resource_id),
            )
        )
    )


def favorite_ids(session, principal, *, resource_type: str) -> set[str]:
    """Every id of this type this person has starred, in one query.

    What a list endpoint calls once and then checks in memory, so serialising
    twenty-five rows costs one query rather than twenty-five.
    """
    if principal is None or not getattr(principal, "user_id", None):
        return set()
    return {
        row[0]
        for row in session.execute(
            select(Favorite.resource_id).where(
                Favorite.user_id == principal.user_id,
                Favorite.resource_type == resource_type,
            )
        ).all()
    }
