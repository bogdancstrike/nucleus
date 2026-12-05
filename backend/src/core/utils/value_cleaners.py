"""Cleaners for typed values: choices, flags, numbers, ranges, ids and JSON objects."""

from __future__ import annotations

from typing import Any, Callable, Iterable

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid


Error = Callable[[str, tuple], ValidationError]


def unknown_named(field: str) -> Error:
    """`Unknown category.` with the value and the allowed list."""
    return lambda value, allowed: ValidationError(
        f"Unknown {field}.", details={field: value, "allowed": list(allowed)})


def not_a(field: str) -> Error:
    """`That is not a severity.` with the value and the allowed list."""
    return lambda value, allowed: ValidationError(
        f"That is not a {field}.", details={field: value, "allowed": list(allowed)})


def one_of_listed(field: str) -> Error:
    """`measure must be one of a, b.` with the field and the allowed list."""
    return lambda value, allowed: ValidationError(
        f"{field} must be one of {', '.join(allowed)}.",
        details={"field": field, "allowed": list(allowed)})


def choice(allowed: Iterable[str], *, error: Error, default: str = "",
           case: Callable[[str], str] = str.upper, strip: bool = False):
    """A value from a closed set, normalised by `case`; absent means `default`."""
    options = tuple(allowed)

    def clean(value: Any, ctx=None) -> str:
        out = str(value or default)
        out = case(out.strip() if strip else out)
        if out not in options:
            raise error(out, options)
        return out

    return clean


def flag(value: Any, ctx=None) -> bool:
    """A schema field's JSON boolean; null is false, and "false" is refused rather than true."""
    return flag_of(value, field=getattr(ctx, "field", "") or "value")


def optional_uuid(field: str):
    """A UUID, or `None` for an empty value."""
    return lambda value, ctx=None: parse_uuid(value, field=field) if value else None


def whole(message: str, *, details: dict[str, Any] | None = None) -> Callable[[Any], int]:
    def parse(value: Any) -> int:
        try:
            return int(value)
        except (TypeError, ValueError, OverflowError) as exc:
            # OverflowError: JSON's 1e400 parses as infinity.
            raise ValidationError(message, details=details) from exc

    return parse


def number(message: str, *, details: dict[str, Any] | None = None) -> Callable[[Any], float]:
    def parse(value: Any) -> float:
        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise ValidationError(message, details=details) from exc

    return parse


def within(low: float, high: float, message: str, *, details: dict[str, Any] | None = None):
    def check(value):
        if not low <= value <= high:
            raise ValidationError(message, details=details)
        return value

    return check


def json_object(message: str, *, details: dict[str, Any] | None = None, falsy_is_empty=True):
    """A JSON object; a falsy value (or only `None`) reads as `{}`."""

    def clean(value: Any, ctx=None) -> dict[str, Any]:
        out = (value or {}) if falsy_is_empty else ({} if value is None else value)
        if not isinstance(out, dict):
            raise ValidationError(message, details=details)
        return out

    return clean


def object_or_null(message: str):
    def clean(value: Any, ctx=None) -> dict[str, Any] | None:
        if value is not None and not isinstance(value, dict):
            raise ValidationError(message)
        return value

    return clean


def flag_of(value: Any, *, field: str, default: bool = False) -> bool:
    """A JSON boolean, or `default` for null/absent; "false" is not True."""
    if value is None:
        return default
    if not isinstance(value, bool):
        raise ValidationError(f"{field} must be true or false.", details={"field": field})
    return value
