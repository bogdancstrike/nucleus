"""Bookmarks and recents — one store for "what have I starred" (§38, §39).
See docs/architecture/backend/favorites.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "favorite_state": ("MAX_FAVORITES", "MAX_RECENTS", "_EXTRA_TYPES", "bookmarkable", "is_favorite_of", "favorite_ids"),
    "favorite_toggle": ("set_favorite", "_refuse_if_full", "_next_position"),
    "favorites_page": ("_serialise", "listing", "remove"),
    "favorite_writes": ("add", "arrange"),
    "recent_items": ("recents", "clear_recents"),
    "recent_visits": ("visit", "_trim_recents"),
})
