"""What a bulk request may do: the action, its changes and who is refused."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from src.core.http.errors import ApiError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.records import writes as writes
from src.services.records.explorer import Resource
from src.services.records.bulk.resolution import ACTIONS


def _refusals(
    resource: Resource, rows: list[Any], action: str, changes: dict[str, Any], *, principal
) -> list[dict[str, Any]]:
    """Why some of these rows cannot be touched, counted by reason.

    Counted rather than listed per row: "12 are already closed" is something a
    reader acts on, and twelve identical lines are something they scroll past.
    """
    reasons: dict[str, int] = {}

    missing = _missing_permission(action, principal=principal)
    if missing and rows:
        reasons[f"Your role does not include {missing}"] = len(rows)
        return [{"reason": reason, "count": count} for reason, count in reasons.items()]

    if action == "update":
        for row in rows:
            if all(getattr(row, name, None) == value for name, value in changes.items()):
                reasons["Already has these values"] = reasons.get("Already has these values", 0) + 1

    return [{"reason": reason, "count": count} for reason, count in sorted(reasons.items())]


def _missing_permission(action: str, *, principal) -> str:
    needed = writes.DELETE_PERMISSION if action == "delete" else writes.UPDATE_PERMISSION
    try:
        principal.require(needed)
    except ApiError:
        return needed
    return ""


def _object(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("The request must be a JSON object.")
    return payload


def _uuids(raw: Any, *, field: str) -> list[UUID]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValidationError(f"{field} must be a list of ids.", details={field: "Expected a list."})
    return [parse_uuid(value, field=field) for value in raw]


def _action(payload: dict[str, Any]) -> str:
    action = str(_object(payload).get("action") or "").strip().lower()
    if action not in ACTIONS:
        raise ValidationError(
            "That is not something this can do to a selection.",
            details={"action": action, "allowed": list(ACTIONS)},
        )
    return action


def _changes(
    session, resource: Resource, action: str, payload: dict[str, Any]
) -> dict[str, Any]:
    """The values an update sets, coerced by the *form's* own declaration.

    `record_writes.coerce` and nothing else: a bulk edit that accepted a status
    the form refuses would be a second, weaker validator on the same column —
    and the way somebody puts a value into the database that no screen can
    produce.
    """
    if action != "update":
        return {}

    raw = _object(payload).get("changes")
    if not isinstance(raw, dict) or not raw:
        raise ValidationError(
            "An update needs at least one field to change.",
            details={"changes": "Send a field name and its new value."},
        )

    values, problems = writes.coerce(session, resource, raw, creating=False)
    if problems:
        first = problems[0]
        raise ValidationError(str(first.get("message")), details=first)
    return values
