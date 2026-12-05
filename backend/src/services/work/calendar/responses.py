"""An invitee's answer to an event (RSVP), and what it changes."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.http.errors import ForbiddenError, ValidationError
from src.core.vocabulary import EVENT_RESPONSE
from src.services.work.calendar.recurrence import VIEW
from src.services.work.calendar.serializers import _serialize
from src.services.work.calendar.event_access import _event


def respond(session, event_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Say whether *you* are coming.

    Needs `calendar.view` and not `calendar.manage`: answering an invitation is
    not editing a calendar. And it writes only the caller's own entry — an
    organiser accepting on somebody's behalf turns an attendance list into a
    guess, which is worse than an empty one.
    """
    principal.require(VIEW)
    row = _event(session, event_id)
    me = getattr(principal, "user_id", None)
    if me is None:
        raise ForbiddenError("Only a signed-in person can answer an invitation.")

    answer = str((payload or {}).get("response") or "").strip().upper()
    if answer not in EVENT_RESPONSE:
        raise ValidationError(
            "Unknown response.",
            details={"response": answer, "allowed": list(EVENT_RESPONSE)},
        )

    entries = [dict(entry) for entry in (row.participants or []) if isinstance(entry, dict)]
    for entry in entries:
        if str(entry.get("user_id")) == str(me):
            entry["response"] = answer
            break
    else:
        raise ForbiddenError("You were not invited to this event.")

    # Reassigned rather than mutated: a JSONB column changed in place is not
    # seen as dirty by SQLAlchemy and the UPDATE never happens.
    row.participants = entries
    session.flush()
    audit.record(
        session,
        action="calendar.respond",
        resource_type="calendar_event",
        resource_id=row.id,
        resource_label=row.title,
        principal=principal,
        metadata={"response": answer},
        message=f"answered {answer.lower().replace('_', ' ')}",
    )
    return _serialize(row, principal)
