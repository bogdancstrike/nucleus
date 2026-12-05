"""Comparing two versions of a record, field by field."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import NotFoundError, ValidationError
from src.services.records.versions.subjects import _subject
from src.services.records.versions.history_view import _resolve, build


def compare(session, resource_type: str, record_id: Any, args, *, principal) -> dict[str, Any]:
    """Two versions side by side, field by field, with the differences marked."""
    subject = _subject(session, str(resource_type), record_id, principal=principal)
    versions = build(session, subject)
    a = _number(args.get("a"), versions, "a", default=max(1, len(versions) - 1))
    b = _number(args.get("b"), versions, "b", default=len(versions))
    left, right = versions[a - 1], versions[b - 1]
    rows = []
    for name, spec in subject.fields.items():
        before, after = left["state"].get(name), right["state"].get(name)
        rows.append({**spec, "a": before, "b": after, "differs": before != after})
    return {
        "a": {k: v for k, v in left.items() if k != "state"},
        "b": {k: v for k, v in right.items() if k != "state"},
        "fields": rows,
        "differences": sum(1 for r in rows if r["differs"]),
        "references": _resolve(session, subject, [left, right]),
    }


def _number(raw: Any, versions: list[dict[str, Any]], name: str, *, default: int | None) -> int:
    if raw in (None, ""):
        if default is None:
            raise ValidationError(f"{name} is required.", details={"field": name})
        return max(1, min(default, len(versions)))
    try:
        number = int(str(raw))
    except ValueError as exc:
        raise ValidationError(f"{name} must be a version number.", details={"field": name}) from exc
    if not 1 <= number <= len(versions):
        raise NotFoundError(f"There is no version {number}.",
                            details={"field": name, "versions": len(versions)})
    return number
