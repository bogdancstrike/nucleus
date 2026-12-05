"""A board's, lane's or card's scalar inputs, checked for type and length.

`str(body.get("name"))` turned `123`, `true`, `{"a": 1}` and a 150-deep list
into names; a wrong type is the client's mistake and is a 400 naming the field.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from src.core.http.errors import ValidationError

#: Long-form text (descriptions) — generous, but not unbounded.
DESCRIPTION_LIMIT = 20_000


def text(body: dict[str, Any], field: str, *, limit: int) -> str:
    """The trimmed string at `field`, "" when absent or null."""
    value = body.get(field)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be text.", details={"field": field})
    value = value.strip()
    if len(value) > limit:
        raise ValidationError(
            f"{field} must be at most {limit} characters.", details={"field": field, "limit": limit}
        )
    return value


def flag(body: dict[str, Any], field: str) -> bool:
    """A JSON boolean at `field`; absent or null is False."""
    value = body.get(field)
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValidationError(f"{field} must be true or false.", details={"field": field})
    return value


def points(value: Any) -> Decimal | None:
    """Story points: a number from 0 to 9999.9, or null."""
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValidationError("story_points must be a number.", details={"field": "story_points"})
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValidationError("story_points must be a number.", details={"field": "story_points"}) from exc
    if not number.is_finite() or number < 0 or number > Decimal("9999.9"):
        raise ValidationError("story_points must be between 0 and 9999.9.", details={"field": "story_points"})
    return number.quantize(Decimal("0.1"))
