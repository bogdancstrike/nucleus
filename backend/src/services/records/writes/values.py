"""Typed values: numbers, moments, documents, references, text."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from sqlalchemy import Integer, Numeric, String, Text

from src.core.http.errors import ValidationError
from src.core.data.query import Field
from src.services.records.explorer import Writable


def _number(field: Field, spec: Writable, raw: Any) -> Any:
    try:
        number = Decimal(str(raw).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(
            f"{field.title} must be a number.", details={"field": field.name, "value": raw}
        ) from exc

    if spec.minimum is not None and number < Decimal(str(spec.minimum)):
        raise _out_of_range(field, spec, number)
    if spec.maximum is not None and number > Decimal(str(spec.maximum)):
        raise _out_of_range(field, spec, number)

    # An `Integer` column given 3.7 stores 3 without complaint in some drivers
    # and raises in others; rounding here means one answer everywhere.
    column_type = getattr(field.column, "type", None)
    if isinstance(column_type, Integer):
        return int(number.to_integral_value())
    if isinstance(column_type, Numeric):
        return number
    return float(number)


def _out_of_range(field: Field, spec: Writable, value: Decimal) -> ValidationError:
    low = "" if spec.minimum is None else f"{spec.minimum:g}"
    high = "" if spec.maximum is None else f"{spec.maximum:g}"
    span = f"between {low} and {high}" if low and high else (f"at least {low}" if low else f"at most {high}")
    return ValidationError(
        f"{field.title} must be {span}.",
        details={"field": field.name, "value": float(value),
                 "minimum": spec.minimum, "maximum": spec.maximum},
    )


def _moment(field: Field, raw: Any) -> datetime:
    """An ISO date or timestamp, stored as an aware UTC moment.

    A bare date is accepted because a date input sends one, and midnight UTC
    is what "due on the 14th" means to a column that has to sort.
    """
    text = str(raw).strip().replace("Z", "+00:00")
    try:
        parsed: date | datetime = datetime.fromisoformat(text)
    except ValueError:
        try:
            parsed = date.fromisoformat(text)
        except ValueError as exc:
            raise ValidationError(
                f"{field.title} must be a date or timestamp.",
                details={"field": field.name, "value": raw},
            ) from exc
    if not isinstance(parsed, datetime):
        parsed = datetime.combine(parsed, datetime.min.time())
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def _text(field: Field, raw: Any) -> str:
    value = str(raw).strip()
    column_type = getattr(field.column, "type", None)
    limit = getattr(column_type, "length", None) if isinstance(column_type, (String, Text)) else None
    if limit and len(value) > limit:
        raise ValidationError(
            f"{field.title} is longer than {limit} characters.",
            details={"field": field.name, "length": len(value), "maximum": limit},
        )
    return value
