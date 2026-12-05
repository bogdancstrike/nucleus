"""Coercing one submitted value to its column's type: enums, booleans, objects."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.core.data.query import Field
from src.services.records.explorer import Writable
from src.services.records.writes.values import _moment, _number, _text
from src.services.records.writes.structured_values import _document, _reference


def _object(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("The record must be a JSON object.")
    return payload


def _value(session, field: Field, spec: Writable, raw: Any) -> Any:
    """One payload value, as the column will store it."""
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return None

    if field.kind == "enum":
        return _enum(field, raw)
    if field.kind == "bool":
        return _bool(field, raw)
    if field.kind == "number":
        return _number(field, spec, raw)
    if field.kind == "datetime":
        return _moment(field, raw)
    if field.kind == "uuid":
        return _reference(session, field, raw)
    if field.kind == "json":
        return _document(field, raw)
    return _text(field, raw)


def _enum(field: Field, raw: Any) -> str:
    value = str(raw).strip().upper()
    if field.choices and value not in field.choices:
        raise ValidationError(
            f"{value} is not a {field.title.lower()} this record can have.",
            details={"field": field.name, "value": value, "allowed": list(field.choices)},
        )
    return value


def _bool(field: Field, raw: Any) -> bool:
    if isinstance(raw, bool):
        return raw
    value = str(raw).strip().lower()
    if value in ("true", "1", "yes"):
        return True
    if value in ("false", "0", "no"):
        return False
    raise ValidationError(
        f"{field.title} must be true or false.", details={"field": field.name, "value": raw}
    )
