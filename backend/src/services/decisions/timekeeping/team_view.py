"""A manager's view of the team's week: who has submitted, hours and approvals."""

from __future__ import annotations

from collections import defaultdict
from datetime import timedelta
from typing import Any

from sqlalchemy import func, select

from src.core.clock import iso, now
from src.models.timekeeping import TimeEntry, Timesheet
from src.services.decisions.timekeeping.common import APPROVE, _day, week_start
from src.services.decisions.timekeeping.weekly import week


def team(session, args, *, principal) -> dict[str, Any]:
    """Every person's week at a glance, for the approver."""
    principal.require(APPROVE)
    from src.models.identity import User

    start = week_start(_day(args.get("week") or now().date(), field="week"))
    end = start + timedelta(days=6)
    sums = {
        user_id: (int(total), int(bill))
        for user_id, total, bill in session.execute(
            select(TimeEntry.user_id, func.sum(TimeEntry.minutes),
                   func.coalesce(func.sum(TimeEntry.minutes).filter(TimeEntry.billable.is_(True)), 0))
            .where(TimeEntry.work_date >= start, TimeEntry.work_date <= end)
            .group_by(TimeEntry.user_id)
        ).all()
    }
    sheets = {
        sheet.user_id: sheet
        for sheet in session.scalars(select(Timesheet).where(Timesheet.week_start == start)).unique()
    }
    ids = set(sums) | set(sheets)
    people = session.scalars(select(User).where(User.id.in_(ids))).unique().all() if ids else []
    rows = []
    for person in people:
        sheet = sheets.get(person.id)
        total, bill = sums.get(person.id, (0, 0))
        rows.append({
            "user": {"id": str(person.id), "name": person.full_name, "avatar_url": person.avatar_url,
                     "job_title": person.job_title},
            "total_minutes": total, "billable_minutes": bill,
            "status": sheet.status if sheet else "DRAFT",
            "approval_id": str(sheet.approval_id) if sheet and sheet.approval_id else None,
            "submitted_at": iso(sheet.submitted_at) if sheet else None,
        })
    rows.sort(key=lambda item: ({"SUBMITTED": 0, "REJECTED": 1, "DRAFT": 2, "APPROVED": 3}[item["status"]],
                                item["user"]["name"]))
    counts = defaultdict(int)
    for row in rows:
        counts[row["status"]] += 1
    return {"week_start": start.isoformat(), "previous_week": (start - timedelta(days=7)).isoformat(),
            "next_week": (start + timedelta(days=7)).isoformat(), "items": rows, "counts": dict(counts)}
