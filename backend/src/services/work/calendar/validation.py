"""An event's payload, checked."""

from __future__ import annotations

from typing import Any

from src.core.utils.cleaners import text
from src.core.utils.value_cleaners import choice, flag, optional_uuid, unknown_named
from src.core.http.errors import ValidationError
from src.core.utils.validation import Field, Schema
from src.core.vocabulary import EVENT_CATEGORY, EVENT_STATUS
from src.services.work.calendar.participant_rules import (
    _optional_moment,
    _validated_participants,
    _validated_recurrence,
    _whole,
)


def _times(out: dict[str, Any], ctx) -> None:
    starts = _optional_moment(ctx.payload.get("starts_at"), "starts_at")
    ends = _optional_moment(ctx.payload.get("ends_at"), "ends_at")
    if not ctx.partial and (starts is None or ends is None):
        raise ValidationError("An event needs a start and an end.")
    if starts is not None:
        out["starts_at"] = starts
    if ends is not None:
        out["ends_at"] = ends
    if starts is not None and ends is not None and ends <= starts:
        raise ValidationError("An event has to end after it starts.")


def _recurrence(out: dict[str, Any], ctx) -> None:
    if not ctx.sent("recurrence"):
        return
    out["recurrence"] = _validated_recurrence(ctx.payload.get("recurrence"))
    if out["recurrence"] is None:
        # A series that stops recurring has no horizon either; leaving the
        # old one would keep the event in a range scan it can never match.
        out["recurrence_until"] = None


def _reminder(raw: Any, ctx) -> int | None:
    if raw is None or raw == "":
        return None
    minutes = _whole(raw, "reminder_minutes")
    if not 0 <= minutes <= 60 * 24 * 14:
        raise ValidationError("A reminder runs from 0 minutes to 14 days before.")
    return minutes


_SCHEMA = Schema([
    Field("title", text(240, required="An event needs a title.")),
    Field("description", text(4000, empty=None), sparse=True),
    Field("location", text(200, empty=None), sparse=True),
    Field("category", choice(EVENT_CATEGORY, default="MEETING", error=unknown_named("category"))),
    Field("status", choice(EVENT_STATUS, default="CONFIRMED", error=unknown_named("status")),
          sparse=True),
    Field("all_day", flag, sparse=True),
    _times,
    Field("participants", lambda raw, ctx: _validated_participants(raw), sparse=True),
    _recurrence,
    Field("recurrence_until", lambda raw, ctx: _optional_moment(raw, "recurrence_until"),
          sparse=True),
    Field("reminder_minutes", _reminder, sparse=True),
    Field("project_id", optional_uuid("project_id"), sparse=True),
    Field("task_id", optional_uuid("task_id"), sparse=True),
    Field("color", lambda raw, ctx: str(raw or "")[:16] or "#5b5bd6", sparse=True),
])


def _validated(payload: dict[str, Any] | None, *, partial: bool) -> dict[str, Any]:
    return _SCHEMA.validate(payload, partial=partial)
