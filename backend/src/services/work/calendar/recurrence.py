"""Expanding events into occurrences: single events, weekly and monthly series."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from src.core.http.errors import ValidationError
from src.models.business import CalendarEvent

#: Reading the calendar and writing to it are separate privileges: everybody
#: needs to know what is happening, and not everybody should be able to put
#: something in somebody else's week.
VIEW = "calendar.view"


MANAGE = "calendar.manage"


#: The widest window one request will answer. A year of a daily series is 365
#: occurrences per event and a request for a decade is not a calendar view —
#: it is a report, and `/api/analysis/run` is where those live.
MAX_WINDOW_DAYS = 400


def _moment(raw: Any, name: str) -> datetime:
    from src.core.utils.clock import parse

    value = parse(str(raw or "")) if raw else None
    if value is None:
        raise ValidationError(f"`{name}` must be an ISO date or timestamp.")
    return value


def _involves(row: CalendarEvent, user_id: UUID) -> bool:
    """Whether this reader organises the event or was invited to it."""
    if row.organizer_id == user_id:
        return True
    return any(
        str(entry.get("user_id")) == str(user_id)
        for entry in (row.participants or [])
        if isinstance(entry, dict)
    )


def _response_of(row: CalendarEvent, user_id: UUID) -> str | None:
    for entry in row.participants or []:
        if isinstance(entry, dict) and str(entry.get("user_id")) == str(user_id):
            return str(entry.get("response") or "NEEDS_ACTION")
    return None
