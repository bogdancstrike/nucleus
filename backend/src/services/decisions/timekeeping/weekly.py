"""The week grid, and setting one cell of it."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso, now
from src.models.decisions.timekeeping import TimeEntry, Timesheet
from src.services.decisions.timekeeping.common import (
    LOCKED,
    TRACK,
    _day,
    _person_for,
    _sheet,
    week_start,
)
from src.services.decisions.timekeeping.entry_rows import _link, serialize


def _sheet_body(sheet: Timesheet | None, start: date, principal) -> dict[str, Any]:
    if sheet is None:
        return {"id": None, "week_start": start.isoformat(), "status": "DRAFT", "submitted_at": None,
                "decided_at": None, "decision_comment": "", "approval_id": None, "decided_by": None}
    return {
        "id": str(sheet.id),
        "week_start": sheet.week_start.isoformat(),
        "status": sheet.status,
        "submitted_at": iso(sheet.submitted_at),
        "decided_at": iso(sheet.decided_at),
        "decision_comment": sheet.decision_comment or "",
        "approval_id": str(sheet.approval_id) if sheet.approval_id else None,
        "decided_by": None,
        "total_minutes": sheet.total_minutes,
    }


def week(session, args, *, principal) -> dict[str, Any]:
    principal.require(TRACK)
    from src.models.identity import User

    user_id = _person_for(session, principal, args.get("user_id"))
    start = week_start(_day(args.get("week") or now().date(), field="week"))
    days = [start + timedelta(days=offset) for offset in range(7)]
    entries = session.scalars(
        select(TimeEntry).where(
            TimeEntry.user_id == user_id, TimeEntry.work_date >= days[0], TimeEntry.work_date <= days[-1]
        ).order_by(TimeEntry.work_date, TimeEntry.started_at.nullslast(), TimeEntry.created_at)
    ).unique().all()
    moment = now()

    rows: dict[tuple[str, str], dict[str, Any]] = {}
    totals = defaultdict(int)
    billable = 0
    for entry in entries:
        body = serialize(entry, moment=moment)
        key = (entry.subject_type, str(entry.subject_id))
        row = rows.setdefault(key, {
            "subject_type": entry.subject_type, "subject_id": str(entry.subject_id),
            "label": entry.subject_label, "link": _link(entry),
            "cells": {day.isoformat(): 0 for day in days}, "total": 0, "billable_minutes": 0,
            "has_timer_or_manual": {day.isoformat(): 0 for day in days},
        })
        minutes = body["minutes"]
        row["cells"][body["work_date"]] += minutes
        row["total"] += minutes
        if entry.source != "GRID":
            row["has_timer_or_manual"][body["work_date"]] += minutes
        if entry.billable:
            row["billable_minutes"] += minutes
            billable += minutes
        totals[body["work_date"]] += minutes

    sheet = _sheet(session, user_id, start)
    person = session.get(User, user_id)
    locked = sheet is not None and sheet.status in LOCKED
    mine = str(user_id) == str(principal.user_id)
    total = sum(totals.values())
    return {
        "user": {"id": str(user_id), "name": person.full_name if person else ""},
        "week_start": start.isoformat(),
        "previous_week": (start - timedelta(days=7)).isoformat(),
        "next_week": (start + timedelta(days=7)).isoformat(),
        "days": [day.isoformat() for day in days],
        "rows": sorted(
            [{**row, "fixed": row.pop("has_timer_or_manual")} for row in rows.values()],
            key=lambda item: -item["total"],
        ),
        "day_totals": {day.isoformat(): totals.get(day.isoformat(), 0) for day in days},
        "total_minutes": total,
        "billable_minutes": billable,
        "entries": [serialize(entry, moment=moment) for entry in entries],
        "timesheet": _sheet_body(sheet, start, principal),
        "locked": locked,
        "can_edit": mine and not locked,
        "can_submit": mine and not locked and total > 0,
    }
