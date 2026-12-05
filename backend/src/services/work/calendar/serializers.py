"""Events and occurrences as the API returns them, and how a series is described."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import iso
from src.core.utils.naming import initials
from src.models.business import CalendarEvent
from src.services.work.calendar.recurrence import MANAGE, _involves, _response_of
from src.services.work.calendar.expansion import Occurrence
from src.services.work.calendar.rule_sentences import describe


def _occurrence(
    item: Occurrence, principal, *, clash: tuple[str, ...] = ()
) -> dict[str, Any]:
    """One occurrence, as a grid draws it."""
    detail = _serialize(item.event, principal)
    me = getattr(principal, "user_id", None)
    detail.update(
        {
            "id": item.id,
            "event_id": str(item.event.id),
            "starts_at": iso(item.starts_at),
            "ends_at": iso(item.ends_at),
            # So a grid can say "every Tuesday" beside the one it is drawing,
            # rather than the reader wondering why editing moves five of them.
            "is_occurrence": item.event.recurrence is not None,
            "day": item.starts_at.date().isoformat(),
            "minutes": int((item.ends_at - item.starts_at).total_seconds() // 60),
            "involves_me": me is not None and _involves(item.event, me),
            "my_response": _response_of(item.event, me) if me is not None else None,
            # Named, not counted: "clashes with the Design review" is
            # actionable and "1 clash" sends somebody hunting for it.
            "clashes_with": list(clash),
        }
    )
    return detail


def _serialize(row: CalendarEvent, principal) -> dict[str, Any]:
    organizer = row.organizer
    me = getattr(principal, "user_id", None)
    return {
        "id": str(row.id),
        "event_id": str(row.id),
        "title": row.title,
        "description": row.description,
        "category": row.category,
        "status": row.status,
        "location": row.location,
        "starts_at": iso(row.starts_at),
        "ends_at": iso(row.ends_at),
        "all_day": bool(row.all_day),
        "organizer": {
            "id": str(row.organizer_id) if row.organizer_id else None,
            "name": organizer.full_name if organizer else None,
        },
        "project_id": str(row.project_id) if row.project_id else None,
        "task_id": str(row.task_id) if row.task_id else None,
        # Initials from `core/utils/naming`, like every other person the platform
        # draws. Computing them in the browser is how "Ada Marie
        # Administrator" came to be `AA` on one screen and `AM` on another.
        "participants": [
            {**entry, "initials": initials(entry.get("name"))}
            for entry in (row.participants or [])
            if isinstance(entry, dict)
        ],
        "recurrence": row.recurrence,
        "recurrence_until": iso(row.recurrence_until),
        "recurrence_text": describe(row.recurrence, row.recurrence_until),
        "reminder_minutes": row.reminder_minutes,
        "color": row.color,
        "involves_me": me is not None and _involves(row, me),
        "my_response": _response_of(row, me) if me is not None else None,
        # The server's answer, so a control is absent or disabled for a reason
        # it knows rather than one the browser guessed (§76).
        "can_edit": _can_edit(row, principal),
    }


def _can_edit(row: CalendarEvent, principal) -> bool:
    if not principal.can(MANAGE):
        return False
    if not row.organizer_id:
        return True
    return row.organizer_id == getattr(principal, "user_id", None) or principal.can(
        "admin.access"
    )
