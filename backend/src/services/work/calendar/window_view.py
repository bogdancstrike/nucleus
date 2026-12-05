"""One window of the calendar: occurrences, clashes and counts."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import selectinload

from src.core.utils.clock import iso
from src.core.http.errors import ValidationError
from src.core.vocabulary import EVENT_CATEGORY, EVENT_RESPONSE, EVENT_STATUS
from src.models.business import CalendarEvent
from src.services.work.calendar.recurrence import MANAGE, MAX_WINDOW_DAYS, VIEW, _involves, _moment
from src.services.work.calendar.expansion import Occurrence, _expand
from src.services.work.calendar.serializers import _occurrence
from src.services.work.calendar.window_extras import _clashes, _counts


def window(session, args, *, principal) -> dict[str, Any]:
    """Every occurrence between `from` and `to`, expanded and ordered.

    The counts and the clash detection are over the whole window rather than
    over a page: a calendar is not paginated, and a month with more events than
    fit is a month whose filters need using.
    """
    principal.require(VIEW)
    start, end = _window_bounds(args)

    statement = (
        select(CalendarEvent)
        .options(selectinload(CalendarEvent.organizer))
        .where(
            CalendarEvent.deleted_at.is_(None),
            # A series can only reach the window if it starts before the end of
            # it — true for single events and recurring ones alike.
            CalendarEvent.starts_at < end,
            # And it must not have finished before the window began. For a
            # series that is `recurrence_until`, which the model materialises
            # so this stays a range scan (§71).
            or_(
                CalendarEvent.recurrence_until >= start,
                CalendarEvent.ends_at >= start,
            ),
        )
    )

    category = str(args.get("category") or "").strip().upper()
    if category:
        if category not in EVENT_CATEGORY:
            raise ValidationError(
                "Unknown category.",
                details={"category": category, "allowed": list(EVENT_CATEGORY)},
            )
        statement = statement.where(CalendarEvent.category == category)

    if str(args.get("hide_cancelled") or "") in ("1", "true", "True"):
        statement = statement.where(CalendarEvent.status != "CANCELLED")

    rows = session.scalars(statement).unique().all()

    mine = str(args.get("mine") or "") in ("1", "true", "True")
    me = getattr(principal, "user_id", None)
    if mine and me is not None:
        rows = [row for row in rows if _involves(row, me)]

    occurrences: list[Occurrence] = []
    for row in rows:
        occurrences.extend(_expand(row, start, end))
    occurrences.sort(key=lambda item: (item.starts_at, item.event.title))

    clashes = _clashes(occurrences, me)
    serialised = [
        _occurrence(item, principal, clash=clashes.get(item.id, ())) for item in occurrences
    ]

    return {
        "from": iso(start),
        "to": iso(end),
        "items": serialised,
        "total": len(serialised),
        "counts": _counts(occurrences, me),
        "categories": list(EVENT_CATEGORY),
        "statuses": list(EVENT_STATUS),
        "responses": list(EVENT_RESPONSE),
        "can_manage": principal.can(MANAGE),
    }


def _window_bounds(args) -> tuple[datetime, datetime]:
    """The requested window, validated.

    Both ends are required. A calendar endpoint that defaulted to "everything"
    would answer a request for a month view by expanding every series the
    database holds, which is the one shape this module exists to avoid.
    """
    start = _moment(args.get("from"), "from")
    end = _moment(args.get("to"), "to")
    if end <= start:
        raise ValidationError("`to` has to come after `from`.")
    if (end - start).days > MAX_WINDOW_DAYS:
        raise ValidationError(
            f"A calendar window is at most {MAX_WINDOW_DAYS} days. "
            "For a longer span, ask the analysis endpoint instead.",
            details={"days": (end - start).days},
        )
    return start, end
