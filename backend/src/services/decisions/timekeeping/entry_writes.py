"""Creating, updating and deleting a time entry."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ConflictError, NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.models.decisions.timekeeping import TimeEntry
from src.services.decisions.timekeeping.common import (
    TRACK,
    _day,
    _minutes,
    _moment,
    _refuse_if_locked,
)
from src.services.decisions.timekeeping.entry_rows import serialize, subject_info
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


def _load(session, ident: Any) -> TimeEntry:
    entry = get_or_404(
        session, TimeEntry, parse_uuid(ident, field="entry_id"), "That time entry does not exist."
    )
    return entry


def _owned(session, ident: Any, principal) -> TimeEntry:
    entry = _load(session, ident)
    if str(entry.user_id) != str(principal.user_id):
        raise NotFoundError("That time entry does not exist.")
    return entry


def _apply_times(entry: TimeEntry, payload: dict[str, Any]) -> None:
    has_span = payload.get("started_at") and payload.get("ended_at")
    if has_span:
        started = _moment(payload.get("started_at"), field="started_at")
        ended = _moment(payload.get("ended_at"), field="ended_at")
        if ended <= started:
            raise ValidationError("The end must be after the start.", details={"field": "ended_at"})
        entry.started_at = started
        entry.ended_at = ended
        entry.minutes = _minutes((ended - started).total_seconds() / 60)
        entry.work_date = started.date() if not payload.get("work_date") else _day(payload.get("work_date"))
    elif "minutes" in payload:
        entry.minutes = _minutes(payload.get("minutes"))
        if entry.minutes == 0:
            raise ValidationError("An entry needs some time in it.", details={"field": "minutes"})
        entry.started_at = None if entry.source != "TIMER" else entry.started_at
    if payload.get("work_date") and not has_span:
        entry.work_date = _day(payload.get("work_date"), field="work_date")


def create(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(TRACK)
    subject_type = string_of(payload.get("subject_type"), field="subject_type")
    info = subject_info(session, subject_type, payload.get("subject_id"))
    if not (payload.get("minutes") or (payload.get("started_at") and payload.get("ended_at"))):
        raise ValidationError("Give a duration, or a start and an end.", details={"field": "minutes"})
    entry = TimeEntry(
        user_id=principal.user_id,
        subject_type=subject_type,
        subject_id=parse_uuid(payload.get("subject_id"), field="subject_id"),
        subject_label=info["label"][:240],
        project_id=info["project_id"],
        customer_id=info["customer_id"],
        work_date=_day(payload.get("work_date") or now().date(), field="work_date"),
        note=string_of(payload.get("note"), field="note").strip() or None,
        billable=flag_of(payload.get("billable"), field="billable", default=True),
        source="MANUAL",
    )
    _apply_times(entry, payload)
    _refuse_if_locked(session, principal.user_id, entry.work_date)
    session.add(entry)
    session.flush()
    audit.record(session, action="CREATE", resource_type="time_entry", resource_id=entry.id,
                 resource_label=entry.subject_label or "", principal=principal,
                 after={"minutes": entry.minutes, "date": entry.work_date.isoformat()}, activity=False,
                 message=f"logged {entry.minutes} minutes on {entry.subject_label}")
    return serialize(entry)


def update(session, ident: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(TRACK)
    entry = _owned(session, ident, principal)
    _refuse_if_locked(session, principal.user_id, entry.work_date)
    if entry.ended_at is None and entry.source == "TIMER":
        raise ConflictError("Stop the timer before editing it.")
    if payload.get("subject_type") or payload.get("subject_id"):
        subject_type = string_of(payload.get("subject_type"), field="subject_type") or entry.subject_type
        info = subject_info(session, subject_type, payload.get("subject_id") or entry.subject_id)
        entry.subject_type = subject_type
        entry.subject_id = parse_uuid(payload.get("subject_id") or entry.subject_id, field="subject_id")
        entry.subject_label = info["label"][:240]
        entry.project_id = info["project_id"]
        entry.customer_id = info["customer_id"]
    _apply_times(entry, payload)
    if "note" in payload:
        entry.note = string_of(payload.get("note"), field="note").strip() or None
    if "billable" in payload:
        entry.billable = flag_of(payload.get("billable"), field="billable")
    _refuse_if_locked(session, principal.user_id, entry.work_date)
    session.flush()
    return serialize(entry)


def delete(session, ident: Any, *, principal) -> dict[str, Any]:
    principal.require(TRACK)
    entry = _owned(session, ident, principal)
    _refuse_if_locked(session, principal.user_id, entry.work_date)
    session.delete(entry)
    session.flush()
    return {"id": str(ident), "removed": True}
