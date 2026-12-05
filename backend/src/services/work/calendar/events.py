"""One event: read, create, change, remove, respond."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.models.business import CalendarEvent
from src.services.work.calendar.recurrence import MANAGE, VIEW
from src.services.work.calendar.serializers import _serialize
from src.services.work.calendar.rule_sentences import _audit_state
from src.services.work.calendar.participants import _answers_kept
from src.services.work.calendar.validation import _validated
from src.services.work.calendar.event_access import _event, _require_organiser


def get(session, event_id: Any, *, principal) -> dict[str, Any]:
    principal.require(VIEW)
    row = _event(session, event_id)
    return _serialize(row, principal)


def create(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(MANAGE)
    values = _validated(payload, partial=False)
    if "participants" in values:
        values["participants"] = _answers_kept(values["participants"], [], principal)
    row = CalendarEvent(organizer_id=getattr(principal, "user_id", None), **values)
    # The organiser is a participant, and accepted: somebody who called the
    # meeting has plainly said they are coming, and an organiser sitting in
    # their own attendee list as "no answer" is a list nobody trusts.
    row.participants = _with_organiser(row.participants, principal)
    session.add(row)
    session.flush()
    audit.record(
        session,
        action="calendar.create",
        resource_type="calendar_event",
        resource_id=row.id,
        resource_label=row.title,
        principal=principal,
        after=_audit_state(row),
    )
    return _serialize(row, principal)


def update(session, event_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Change an event — and, for a series, every occurrence of it.

    Stated rather than implied: an editor that silently changed only the
    occurrence somebody clicked, or silently changed all of them, is an editor
    that loses an afternoon either way. The single-occurrence exception is a
    second table and a question nobody has asked yet (see the module docstring).
    """
    principal.require(MANAGE)
    row = _event(session, event_id)
    _require_organiser(row, principal)
    before = _audit_state(row)
    values = _validated(payload, partial=True)
    if "participants" in values:
        values["participants"] = _answers_kept(values["participants"], row.participants, principal)
    for name, value in values.items():
        setattr(row, name, value)
    session.flush()
    audit.record(
        session,
        action="calendar.update",
        resource_type="calendar_event",
        resource_id=row.id,
        resource_label=row.title,
        principal=principal,
        before=before,
        after=_audit_state(row),
    )
    return _serialize(row, principal)


def remove(session, event_id: Any, *, principal) -> dict[str, Any]:
    """Cancel an event.

    A soft delete *and* a cancelled status, because the two answer different
    questions: the row stays for the audit trail, and anything still reading
    the event — a project page, a report — sees that it is not happening.
    """
    principal.require(MANAGE)
    row = _event(session, event_id)
    _require_organiser(row, principal)
    row.status = "CANCELLED"
    row.deleted_at = now()
    session.flush()
    audit.record(
        session,
        action="calendar.delete",
        resource_type="calendar_event",
        resource_id=row.id,
        resource_label=row.title,
        principal=principal,
        before=_audit_state(row),
    )
    return {"deleted": True, "id": str(row.id)}


def _with_organiser(participants: Any, principal) -> list[dict[str, Any]] | None:
    me = getattr(principal, "user_id", None)
    if me is None:
        return participants
    entries = [dict(entry) for entry in (participants or []) if isinstance(entry, dict)]
    if any(str(entry.get("user_id")) == str(me) for entry in entries):
        return entries or None
    entries.insert(
        0,
        {
            "user_id": str(me),
            "name": getattr(principal, "full_name", None),
            "email": getattr(principal, "email", None),
            "response": "ACCEPTED",
        },
    )
    return entries
