"""A sprint's writable fields, capacity and window checks, and its audit line."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from src.core import audit
from src.core.http.errors import ValidationError


def _body(payload: Any) -> dict[str, Any]:
    return payload if isinstance(payload, dict) else {}


def _capacity(raw: Any) -> Decimal | None:
    if raw is None or raw == "":
        return None
    try:
        value = Decimal(str(raw))
    except Exception as exc:  # noqa: BLE001 - any unparsable value is the same answer
        raise ValidationError("Capacity is a number of points.", details={"capacity_points": raw}) from exc
    if value < 0 or value > 9999:
        raise ValidationError("Capacity is between 0 and 9999 points.", details={"capacity_points": raw})
    return value


def _check_window(start: date | None, end: date | None) -> None:
    if start and end and end < start:
        raise ValidationError(
            "A sprint cannot end before it starts.",
            details={"start_date": start.isoformat(), "end_date": end.isoformat()},
        )


def _audit(session, row, action: str, principal, message: str) -> None:
    audit.record(
        session, action=action, resource_type="sprint", resource_id=row.id,
        resource_label=row.name, principal=principal,
        after={"state": row.state, "name": row.name}, message=message,
        project_id=row.project_id,
    )
