"""The rows a selection resolves to, and what refuses them."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

from src.services.records.detail import _lookup
from src.services.records.explorer import Resource, statement_for

#: What a bulk gesture may do. Deliberately short: these are the two verbs a
#: list offers, and each maps onto a write that already exists with its own
#: permission and its own audit action.
ACTIONS = ("update", "delete")


#: The most rows one gesture may touch.
#:
#: Not a technical limit — the statement would happily update a hundred
#: thousand — but the point past which "are you sure" stops being a real
#: question. A reader who has just been told that this will change 40,000
#: records has no way to check that number, and the recovery from a wrong
#: filter is a restore. A refusal that names the cap and the count is something
#: they can act on: narrow the filter, or ask for it deliberately in pieces.
MAX_ROWS = 500


@dataclass(frozen=True)
class Selection:
    """Which records a gesture is about.

    Both halves at once, because that is what a list actually produces: a
    reader ticks three rows on page one, then presses "select everything
    matching", then unticks one. `excluded` is what makes the last of those
    expressible — without it the only way to say "all of these except that
    one" is to send four hundred and ninety-nine ids.
    """

    ids: tuple[UUID, ...]
    query: dict[str, Any] | None
    excluded: frozenset[UUID]

    @property
    def by_filter(self) -> bool:
        return self.query is not None


def _rows(session, resource: Resource, selection: Selection, *, principal) -> list[Any]:
    """The live rows a selection names, in a stable order, without duplicates.

    One list rather than a count and then a fetch: the count a reader confirmed
    and the rows a write touches have to be the same set, and two queries a
    second apart are two answers when somebody else is working.
    """
    found: dict[UUID, Any] = {}

    if selection.query is not None:
        statement = statement_for({**selection.query, "resource_type": resource.key},
                                  principal=principal)
        # One more than the cap, so "over the limit" can be reported exactly
        # without loading two hundred thousand rows to count them.
        for row in session.scalars(statement.limit(MAX_ROWS + 1)):
            found[row.id] = row

    if selection.ids:
        for row in session.scalars(_lookup(resource, list(selection.ids))):
            found[row.id] = row

    for excluded in selection.excluded:
        found.pop(excluded, None)

    return list(found.values())
