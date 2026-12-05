"""What a calendar window adds to its events: clashes and per-day counts."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from src.services.work.calendar.recurrence import _involves, _response_of
from src.services.work.calendar.expansion import Occurrence


def _clashes(occurrences: list[Occurrence], me: UUID | None) -> dict[str, tuple[str, ...]]:
    """Which of *this reader's* occurrences overlap each other.

    A clash is a fact about a person, not about a pair of events: the same two
    meetings are a problem for the two people in both and no business of
    anybody else's. So this is computed over the window that was asked for, for
    the person who asked — and never stored.

    Linear over a sorted list rather than every pair: a month with two hundred
    occurrences is 20,000 comparisons the naive way, on every month a reader
    pages through.
    """
    if me is None:
        return {}
    theirs = [
        item
        for item in occurrences
        if _involves(item.event, me) and item.event.status != "CANCELLED"
    ]
    found: dict[str, list[str]] = {}
    for index, item in enumerate(theirs):
        for other in theirs[index + 1 :]:
            if other.starts_at >= item.ends_at:
                # Sorted by start, so nothing after this one can overlap either.
                break
            if item.event.all_day or other.event.all_day:
                # An all-day marker is not a double booking. A public holiday
                # clashing with every meeting in it would flag the whole week.
                continue
            found.setdefault(item.id, []).append(other.event.title)
            found.setdefault(other.id, []).append(item.event.title)
    return {key: tuple(value) for key, value in found.items()}


def _counts(occurrences: list[Occurrence], me: UUID | None) -> dict[str, Any]:
    """What the window adds up to, computed over all of it (§44)."""
    by_category: dict[str, int] = {}
    mine = 0
    awaiting = 0
    for item in occurrences:
        by_category[item.event.category] = by_category.get(item.event.category, 0) + 1
        if me is not None and _involves(item.event, me):
            mine += 1
            if _response_of(item.event, me) == "NEEDS_ACTION":
                awaiting += 1
    return {
        "total": len(occurrences),
        "mine": mine,
        # The number that is actually a to-do list: invitations nobody has
        # answered are the only calendar count worth acting on.
        "awaiting_response": awaiting,
        "by_category": by_category,
    }
