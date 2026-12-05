"""Validating an event's participants and its recurrence rule."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.vocabulary import EVENT_FREQUENCY, EVENT_RESPONSE
from src.services.work.calendar.series_rules import _WEEKDAY_INDEX, WEEKDAYS
from src.core.utils.cleaners import string_of


def _validated_participants(raw: Any) -> list[dict[str, Any]] | None:
    """The attendee list, with each entry's own response preserved.

    A response defaults to `NEEDS_ACTION` and is never invented as "accepted":
    the point of the column is to distinguish somebody who agreed to come from
    somebody who has not looked yet.
    """
    if raw in (None, []):
        return None
    if not isinstance(raw, list):
        raise ValidationError("participants must be a list")
    if len(raw) > 200:
        raise ValidationError("An event takes at most 200 participants.")

    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw:
        if isinstance(item, str):
            item = {"user_id": item}
        if not isinstance(item, dict) or not item.get("user_id"):
            raise ValidationError("each participant needs a user_id")
        user_id = str(parse_uuid(item["user_id"], field="participants"))
        if user_id in seen:
            continue
        seen.add(user_id)
        response = (string_of(item.get("response"), field="response") or "NEEDS_ACTION").upper()
        entries.append(
            {
                "user_id": user_id,
                "name": string_of(item.get("name"), field="name")[:160] or None,
                "email": string_of(item.get("email"), field="email")[:255] or None,
                "response": response if response in EVENT_RESPONSE else "NEEDS_ACTION",
            }
        )
    return entries or None


def _validated_recurrence(raw: Any) -> dict[str, Any] | None:
    """An RRULE-shaped document the expander can actually read.

    Validated on write rather than tolerated on read, because a rule the
    expander does not understand produces a series *nobody ever sees* — the
    quietest possible failure, and the reason `_expand` falls back to a single
    occurrence rather than to nothing.
    """
    if raw in (None, {}, ""):
        return None
    if not isinstance(raw, dict):
        raise ValidationError("recurrence must be an object")

    frequency = string_of(raw.get("freq"), field="freq").upper()
    if frequency not in EVENT_FREQUENCY:
        raise ValidationError(
            "A repeat is daily, weekly or monthly.",
            details={"freq": frequency, "allowed": list(EVENT_FREQUENCY)},
        )
    interval = _whole(raw.get("interval") or 1, "interval")
    if not 1 <= interval <= 52:
        raise ValidationError("A repeat interval runs from 1 to 52.")

    rule: dict[str, Any] = {"freq": frequency, "interval": interval}
    days = [str(code).upper() for code in (raw.get("byday") or [])]
    unknown = [code for code in days if code not in _WEEKDAY_INDEX]
    if unknown:
        raise ValidationError(
            "Unknown weekday.", details={"byday": unknown, "allowed": list(WEEKDAYS)}
        )
    if days:
        rule["byday"] = sorted(set(days), key=lambda code: _WEEKDAY_INDEX[code])
    return rule


def _optional_moment(raw: Any, name: str) -> datetime | None:
    if raw in (None, ""):
        return None
    from src.core.utils.clock import parse

    value = parse(str(raw))
    if value is None:
        raise ValidationError(f"`{name}` must be an ISO date or timestamp.")
    return value


def _whole(value: Any, name: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{name} must be a whole number") from error
