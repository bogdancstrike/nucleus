"""Groups (§11): sets of people, and the permissions being in one adds.
See docs/architecture/backend/groups.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "checks": ("VIEW_PERMISSION", "MEMBERS_PERMISSION", "GRANTS_PERMISSION", "_NAME", "MAX_MEMBERS", "_slug", "_checked_name", "_checked_kind", "_checked_grants"),
    "group_catalogue": ("_fields", "DEFAULT_COLUMNS", "_statement", "summarise", "catalogue"),
    "listing_view": ("_member_counts", "listing", "_group", "entry"),
    "group_creation": ("create",),
    "changes": ("update", "set_grants"),
    "members": ("set_members", "remove"),
})
