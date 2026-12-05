"""Permissions, limits and the helpers every time view shares: days, people, subjects, locks."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import select

from src.core.http.errors import ConflictError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.models.decisions.timekeeping import Timesheet

TRACK = "time.track"


APPROVE = "time.approve"


LOCKED = ("SUBMITTED", "APPROVED")


#: A day longer than this is a timer somebody forgot, not a day of work.
MAX_ENTRY_MINUTES = 16 * 60


def week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


def _day(value: Any, *, field: str = "date") -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be a date (YYYY-MM-DD).", details={"field": field}) from exc


def _moment(value: Any, *, field: str) -> datetime:
    from src.core.utils.clock import parse

    try:
        parsed = parse(str(value)) if value else None
    except (TypeError, ValueError):
        parsed = None
    if parsed is None:
        raise ValidationError(f"{field} must be a date and time.", details={"field": field})
    return parsed


def _minutes(value: Any, *, field: str = "minutes") -> int:
    try:
        minutes = int(round(float(value)))
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be a number of minutes.", details={"field": field}) from exc
    if minutes < 0 or minutes > MAX_ENTRY_MINUTES:
        raise ValidationError(
            f"{field} must be between 0 and {MAX_ENTRY_MINUTES} minutes.", details={"field": field}
        )
    return minutes


def _person_for(session, principal, user_id: Any) -> UUID:
    """Whose time a request is about — mine unless I may read others'."""
    if not user_id or str(user_id) == str(principal.user_id):
        return principal.user_id
    if not principal.can(APPROVE):
        principal.require(APPROVE)
    return parse_uuid(user_id, field="user_id")


def _sheet(session, user_id: Any, start: date) -> Timesheet | None:
    return session.scalars(
        select(Timesheet).where(Timesheet.user_id == user_id, Timesheet.week_start == start)
    ).first()


def _refuse_if_locked(session, user_id: Any, day: date) -> None:
    sheet = _sheet(session, user_id, week_start(day))
    if sheet is not None and sheet.status in LOCKED:
        raise ConflictError(
            f"The week of {sheet.week_start.isoformat()} is {sheet.status.lower()} and locked.",
            details={"week": sheet.week_start.isoformat(), "status": sheet.status},
        )
