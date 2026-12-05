"""Announcement categories, severities and statuses; audience, read receipts and one notice as the API returns it."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError

#: Reading needs nothing: a notice is addressed to everybody by definition.
#: Writing one is a broadcast, and that is the privilege.
MANAGE_PERMISSION = "announcements.manage"


#: What sort of notice it is. Not free text: the reader's filter strip is built
#: from this, and a category somebody typed once is a chip that appears for one
#: notice and confuses everybody who sees it.
CATEGORIES: tuple[tuple[str, str], ...] = (
    ("RELEASE", "Releases"),
    ("MAINTENANCE", "Maintenance"),
    ("INCIDENT", "Incidents"),
    ("POLICY", "Policy"),
    ("NEWS", "News"),
)


#: How loudly. The same three words notifications use, so a reader learns one
#: vocabulary rather than one per page.
SEVERITIES: tuple[str, ...] = ("INFO", "WARNING", "CRITICAL")


#: The lifecycle. `EXPIRED` is deliberately absent — see the module docstring.
STATUSES: tuple[str, ...] = ("DRAFT", "SCHEDULED", "PUBLISHED", "ARCHIVED")


CATEGORY_LABELS = dict(CATEGORIES)


def _category(raw: Any) -> str:
    value = str(raw or "").strip().upper()
    if not value:
        return ""
    return _one_of(value, tuple(key for key, _ in CATEGORIES), "category")


def _one_of(raw: Any, allowed: tuple[str, ...], field: str) -> str:
    value = str(raw or "").strip().upper()
    if value not in allowed:
        raise ValidationError(
            f"That is not a {field}.", details={field: value, "allowed": list(allowed)},
        )
    return value
