"""Bulk actions: the selection, a preview, and applying it."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.services.records.bulk.outcomes import SAMPLE, _describes, _plain
from src.services.records.bulk.resolution import MAX_ROWS, Selection, _rows
from src.services.records.bulk.change_rules import _action, _changes, _object, _refusals, _uuids
from src.services.records.explorer import resource_for


#: Acting on a whole selection at once (§43).
BULK_PERMISSION = "records.bulk"


def parse_selection(payload: dict[str, Any]) -> Selection:
    """Read a selection off a request body, refusing an empty one."""
    body = _object(payload)
    raw = body.get("selection") if isinstance(body.get("selection"), dict) else body
    ids = tuple(_uuids(raw.get("ids"), field="ids"))
    excluded = frozenset(_uuids(raw.get("excluded"), field="excluded"))
    query = raw.get("query") if isinstance(raw.get("query"), dict) else None

    if not ids and query is None:
        # A gesture over nothing is a mistake somewhere upstream, and applying
        # it silently to zero rows would report "0 changed" as a success.
        raise ValidationError(
            "Nothing is selected.",
            details={"selection": "Send ids, a query, or both."},
        )
    return Selection(ids=ids, query=query, excluded=excluded)


def preview(session, resource_type: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """What this gesture would do, before it does it (§75)."""
    resource = resource_for(resource_type, principal=principal)
    selection = parse_selection(payload)
    action = _action(payload)
    # Validated here so a malformed change is a bad request on the *preview*,
    # which is where the reader still has the form open.
    changes = _changes(session, resource, action, payload)

    rows = _rows(session, resource, selection, principal=principal)
    by_hand = [row for row in rows if row.id in set(selection.ids)]
    counts = {
        "total": len(rows),
        "by_hand": len(by_hand),
        # The rows only the filter chose. Reported separately because the two
        # are trusted differently: ticking a box is knowing what is in it.
        "by_filter": len(rows) - len(by_hand),
    }

    refusals = _refusals(resource, rows, action, changes, principal=principal)
    return {
        "resource_type": resource.key,
        "action": action,
        "changes": {name: _plain(value) for name, value in changes.items()},
        **counts,
        "limit": MAX_ROWS,
        # Over the cap is reported rather than raised: the reader needs the
        # number to know how much to narrow by, and an error body is a worse
        # place to read it than the dialog they are already looking at.
        "over_limit": len(rows) > MAX_ROWS,
        "sample": [
            {"id": str(row.id), "title": resource.label_for(row)} for row in rows[:SAMPLE]
        ],
        "refused": refusals,
        "eligible": len(rows) - sum(reason["count"] for reason in refusals),
        "describes": _describes(resource, selection, counts),
    }
