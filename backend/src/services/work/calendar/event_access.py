"""Loading an event and the organiser-only rule."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ForbiddenError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.models.business import CalendarEvent


def _event(session, event_id: Any) -> CalendarEvent:
    """One event by id, accepting an occurrence id for the series it belongs to.

    Deliberately tolerant: the grid hands back the id it was given, and making
    every caller remember to split on the colon is a bug waiting for the one
    call site that forgets.
    """
    raw = str(event_id or "").split(":", 1)[0]
    row = get_or_404(
        session,
        CalendarEvent,
        parse_uuid(raw, field="event_id"),
        "That event does not exist.",
        live=True,
    )
    return row


def _require_organiser(row: CalendarEvent, principal) -> None:
    """Only the organiser changes an event — or an administrator.

    An event sits in other people's weeks, so "anybody who may write to the
    calendar may rewrite yours" is the wrong default. `admin.access` is the
    exception because somebody has to be able to cancel a meeting whose
    organiser has left.
    """
    if row.organizer_id and row.organizer_id != getattr(principal, "user_id", None):
        if not principal.can("admin.access"):
            raise ForbiddenError("Only the organiser of an event can change it.")
