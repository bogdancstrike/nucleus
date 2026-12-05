"""What happens when a submitted timesheet is approved, withdrawn or described in the approvals inbox."""

from __future__ import annotations

from collections import defaultdict
from datetime import timedelta
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.models.decisions.timekeeping import TimeEntry, Timesheet
from src.services.decisions.timekeeping.common import _day


def _apply_timesheet(session, row, *, approved: bool, principal, comment: str) -> None:
    sheet = get_or_404(
        session,
        Timesheet,
        parse_uuid((row.payload or {}).get("timesheet_id"), field="timesheet_id"),
        "The timesheet no longer exists.",
    )
    sheet.status = "APPROVED" if approved else "REJECTED"
    sheet.decided_at = now()
    sheet.decided_by_id = principal.user_id
    sheet.decision_comment = comment or None


def _withdraw_timesheet(session, row) -> None:
    sheet = session.get(Timesheet, parse_uuid((row.payload or {}).get("timesheet_id"), field="timesheet_id"))
    if sheet is not None and sheet.status == "SUBMITTED":
        sheet.status = "DRAFT"
        sheet.submitted_at = None


def _describe_timesheet(session, row) -> dict[str, Any]:
    payload = row.payload or {}
    start = _day(payload.get("week_start"), field="week_start")
    end = start + timedelta(days=6)
    entries = session.scalars(
        select(TimeEntry).where(TimeEntry.user_id == row.requester_id, TimeEntry.work_date >= start,
                                TimeEntry.work_date <= end)
    ).unique().all()
    per_day = defaultdict(int)
    per_subject: dict[str, int] = defaultdict(int)
    for entry in entries:
        per_day[entry.work_date.isoformat()] += entry.minutes
        per_subject[entry.subject_label or "—"] += entry.minutes
    return {
        "facts": [
            {"label": "Week", "value": f"{start.isoformat()} → {end.isoformat()}"},
            {"label": "Total", "value": f"{payload.get('total_minutes', 0) / 60:.1f} h"},
            {"label": "Billable", "value": f"{payload.get('billable_minutes', 0) / 60:.1f} h"},
        ],
        "days": [{"date": (start + timedelta(days=i)).isoformat(),
                  "minutes": per_day.get((start + timedelta(days=i)).isoformat(), 0)} for i in range(7)],
        "subjects": [{"label": label, "minutes": minutes}
                     for label, minutes in sorted(per_subject.items(), key=lambda item: -item[1])[:8]],
    }
