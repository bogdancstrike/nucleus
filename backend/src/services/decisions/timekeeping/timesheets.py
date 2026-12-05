"""Submitting a week for approval, and the team's timesheets."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import func, select

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ConflictError, ValidationError
from src.models.decisions.timekeeping import TimeEntry, Timesheet
from src.services.decisions import approvals
from src.services.decisions.approvals import Provider
from src.services.decisions.timekeeping.common import (
    APPROVE,
    LOCKED,
    TRACK,
    _day,
    _sheet,
    week_start,
)
from src.services.decisions.timekeeping.timer import _running
from src.services.decisions.timekeeping.weekly import week
from src.services.decisions.timekeeping.approval_hooks import (
    _apply_timesheet,
    _describe_timesheet,
    _withdraw_timesheet,
)
from src.core.utils.cleaners import string_of


def submit_week(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(TRACK)
    from src.models.identity import User

    start = week_start(_day(payload.get("week") or now().date(), field="week"))
    end = start + timedelta(days=6)
    totals = session.execute(
        select(func.coalesce(func.sum(TimeEntry.minutes), 0),
               func.coalesce(func.sum(TimeEntry.minutes).filter(TimeEntry.billable.is_(True)), 0))
        .where(TimeEntry.user_id == principal.user_id, TimeEntry.work_date >= start,
               TimeEntry.work_date <= end)
    ).one()
    if not totals[0]:
        raise ValidationError("There is no time in this week to submit.")
    if _running(session, principal.user_id) is not None and start <= now().date() <= end:
        raise ConflictError("Stop the running timer before submitting this week.")
    sheet = _sheet(session, principal.user_id, start)
    if sheet is not None and sheet.status in LOCKED:
        raise ConflictError(f"This week is already {sheet.status.lower()}.")
    if sheet is None:
        sheet = Timesheet(user_id=principal.user_id, week_start=start)
        session.add(sheet)
    sheet.status = "SUBMITTED"
    sheet.total_minutes = int(totals[0])
    sheet.billable_minutes = int(totals[1])
    sheet.submitted_at = now()
    sheet.decided_at = None
    sheet.decided_by_id = None
    sheet.decision_comment = None
    session.flush()

    me = session.get(User, principal.user_id)
    manager_id = me.manager_id if me is not None else None
    if manager_id is not None:
        manager = session.get(User, manager_id)
        if manager is None or manager.role is None or APPROVE not in (manager.role.permissions or []):
            manager_id = None
    hours = sheet.total_minutes / 60
    request = approvals.submit(
        session,
        kind="timesheet",
        requester_id=principal.user_id,
        requester_label=principal.full_name,
        title=f"Timesheet · week of {start.strftime('%d %b %Y')} · {hours:.1f} h",
        summary=string_of(payload.get("note"), field="note").strip()
        or f"{hours:.1f} hours, {sheet.billable_minutes / 60:.1f} billable.",
        subject_type="timesheet",
        subject_id=sheet.id,
        subject_label=f"{principal.full_name} · {start.isoformat()}",
        link=f"/time?tab=week&week={start.isoformat()}&user={principal.user_id}",
        payload={"timesheet_id": str(sheet.id), "week_start": start.isoformat(),
                 "total_minutes": sheet.total_minutes, "billable_minutes": sheet.billable_minutes},
        assignee_id=manager_id,
    )
    sheet.approval_id = request.id
    session.flush()
    audit.record(session, action="SUBMIT", resource_type="timesheet", resource_id=sheet.id,
                 resource_label=f"{principal.full_name} {start.isoformat()}", principal=principal,
                 after={"total_minutes": sheet.total_minutes}, message=f"submitted the week of {start.isoformat()}")
    return week(session, {"week": start.isoformat()}, principal=principal)


approvals.register(Provider(
    kind="timesheet", label="Timesheets", icon="clock", decide_permission=APPROVE, sla_hours=48,
    apply=_apply_timesheet, describe=_describe_timesheet,
    extra={"on_withdraw": _withdraw_timesheet},
))
