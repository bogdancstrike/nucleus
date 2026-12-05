"""Applying one change to every record of a selection, with the partial results."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ApiError, ValidationError
from src.services.records import writes as writes
from src.services.records.bulk.outcomes import SAMPLE, _outcome, apply_rows
from src.services.records.bulk.resolution import MAX_ROWS, _rows
from src.services.records.bulk.change_rules import _action, _changes, _object
from src.services.records.explorer import resource_for
from src.services.records.bulk.selection import BULK_PERMISSION, parse_selection


def apply(session, resource_type: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Do it, and report both halves of what happened (§43)."""
    if isinstance(payload, dict) and "rows" in payload:
        return apply_rows(session, resource_type, payload, principal=principal)
    resource = resource_for(resource_type, principal=principal)
    selection = parse_selection(payload)
    action = _action(payload)
    changes = _changes(session, resource, action, payload)

    # The permission is required once, before anything is touched. Per row it
    # would be the same answer every time, and a gesture that changed the first
    # forty rows and then discovered it was not allowed is worse than one that
    # never started.
    principal.require(
        BULK_PERMISSION,
        writes.DELETE_PERMISSION if action == "delete" else writes.UPDATE_PERMISSION,
    )
    raw_changes = dict(_object(payload).get("changes") or {}) if action == "update" else {}

    rows = _rows(session, resource, selection, principal=principal)
    if len(rows) > MAX_ROWS:
        raise ValidationError(
            f"That would change {len(rows)} records, and {MAX_ROWS} is the most one "
            "action may touch. Narrow the selection.",
            details={"matched": len(rows), "limit": MAX_ROWS},
        )

    applied: list[dict[str, Any]] = []
    unchanged: list[dict[str, Any]] = []
    failed: list[dict[str, Any]] = []
    held: list[dict[str, Any]] = []

    for row in rows:
        entry = {"id": str(row.id), "title": resource.label_for(row)}
        # A savepoint per row, so one refusal does not undo the rows before it.
        # Without it a single lost race turns forty-nine applied writes into
        # nothing, and the reader is told "1 failed" about a list that did not
        # change at all.
        nested = session.begin_nested()
        try:
            if action == "delete":
                writes.remove_row(session, resource, row, principal=principal)
                applied.append(entry)
            else:
                # The same approval rules as a single save: an edit a rule
                # says needs a second pair of eyes is held, not applied.
                held_request = writes.update_requested.first(
                    session, resource, row, dict(changes), raw_changes, principal=principal
                )
                if held_request is not None:
                    held.append({**entry, "pending_approval": held_request})
                else:
                    moved = writes.apply_values(
                        session, resource, row, dict(changes), principal=principal
                    )
                    (applied if moved else unchanged).append(entry)
            nested.commit()
        except ApiError as error:
            nested.rollback()
            failed.append({**entry, "error": error.code, "message": str(error.message)})

    return {
        "resource_type": resource.key,
        "action": action,
        "requested": len(rows),
        "applied": len(applied),
        # Not a failure and not a change: a row that already had the value.
        # Folding these into "applied" would report a no-op as work done, and
        # folding them into "failed" would report it as a problem.
        "unchanged": len(unchanged),
        "failed": failed,
        "held": held,
        "records": applied[:SAMPLE],
        "message": _outcome(resource, action, len(applied), len(unchanged), failed),
    }
