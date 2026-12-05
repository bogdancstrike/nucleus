"""Saving one row of a grid edit: coerce, guard the race, honour approval rules, apply."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from src.core.http.errors import ApiError
from src.services.records import writes as writes


def _failed(entry: dict[str, Any], error: str, message: str, problems: list | None = None) -> dict[str, Any]:
    entry.update(status="failed", error=error, message=message, problems=problems or [])
    return entry


def _save_row(session, resource, row, identifier: UUID, item: dict[str, Any], *, principal) -> dict[str, Any]:
    """One row's result: applied, unchanged, held for approval, or failed with every problem.

    A savepoint per row, so one refusal does not undo the rows saved before it.
    """
    if row is None:
        return _failed({"id": str(identifier), "title": ""}, "not_found", "This record no longer exists.")
    entry: dict[str, Any] = {"id": str(row.id), "title": resource.label_for(row)}
    values, problems = writes.coerce(session, resource, item["changes"], creating=False)
    if problems:
        return _failed(entry, "validation_failed",
                       f"{len(problems)} value{'s' if len(problems) != 1 else ''} refused.",
                       [{"field": p["field"], "message": p["message"]} for p in problems])
    nested = session.begin_nested()
    try:
        writes._refuse_a_lost_race(resource, row, item.get("expected_updated_at"))
        # A grid save is as subject to approval rules as a form save.
        held_request = writes.update_requested.first(
            session, resource, row, values, item["changes"], principal=principal
        )
        if held_request is not None:
            nested.commit()
            entry.update(status="held", pending_approval=held_request, problems=[], message="Held for approval.")
            return entry
        moved = writes.apply_values(session, resource, row, values, principal=principal)
        nested.commit()
    except ApiError as error:
        nested.rollback()
        return _failed(entry, error.code, str(error.message))
    updated = getattr(row, "updated_at", None)
    entry.update(status="applied" if moved else "unchanged", changed=sorted(moved), problems=[],
                 updated_at=updated.isoformat() if updated else None)
    return entry
