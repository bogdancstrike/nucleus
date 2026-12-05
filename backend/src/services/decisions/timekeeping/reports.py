"""Time reports, the CSV export, and time logged against a record."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from sqlalchemy import func, or_, select

from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.models.decisions.timekeeping import TimeEntry
from src.services.decisions.timekeeping.common import APPROVE, TRACK, _day

GROUPS = ("person", "project", "customer", "subject", "day")


def _report_clauses(session, args, principal) -> list:
    clauses = []
    if not principal.can(APPROVE):
        clauses.append(TimeEntry.user_id == principal.user_id)
    elif args.get("user_id"):
        clauses.append(TimeEntry.user_id == parse_uuid(args.get("user_id"), field="user_id"))
    start = _day(args.get("from"), field="from") if args.get("from") else now().date() - timedelta(days=29)
    end = _day(args.get("to"), field="to") if args.get("to") else now().date()
    if end < start:
        raise ValidationError("The end of the range is before its start.", details={"field": "to"})
    clauses += [TimeEntry.work_date >= start, TimeEntry.work_date <= end,
                or_(TimeEntry.ended_at.is_not(None), TimeEntry.source != "TIMER")]
    if args.get("billable") in ("true", "false"):
        clauses.append(TimeEntry.billable.is_(args.get("billable") == "true"))
    if args.get("project_id"):
        clauses.append(TimeEntry.project_id == parse_uuid(args.get("project_id"), field="project_id"))
    if args.get("customer_id"):
        clauses.append(TimeEntry.customer_id == parse_uuid(args.get("customer_id"), field="customer_id"))
    return clauses


def report(session, args, *, principal) -> dict[str, Any]:
    principal.require(TRACK)
    from src.models.business import Customer, Project
    from src.models.identity import User

    group = str(args.get("group_by") or "person")
    if group not in GROUPS:
        raise ValidationError(f"Cannot group by {group!r}.", details={"allowed": GROUPS})
    clauses = _report_clauses(session, args, principal)
    billable_sum = func.coalesce(func.sum(TimeEntry.minutes).filter(TimeEntry.billable.is_(True)), 0)
    if group == "person":
        statement = (select(User.id, User.full_name, func.sum(TimeEntry.minutes), billable_sum, func.count())
                     .join(User, User.id == TimeEntry.user_id).group_by(User.id, User.full_name))
    elif group == "project":
        statement = (select(Project.id, Project.name, func.sum(TimeEntry.minutes), billable_sum, func.count())
                     .outerjoin(Project, Project.id == TimeEntry.project_id).group_by(Project.id, Project.name))
    elif group == "customer":
        statement = (select(Customer.id, Customer.name, func.sum(TimeEntry.minutes), billable_sum, func.count())
                     .outerjoin(Customer, Customer.id == TimeEntry.customer_id)
                     .group_by(Customer.id, Customer.name))
    elif group == "subject":
        statement = (select(TimeEntry.subject_id, TimeEntry.subject_label, func.sum(TimeEntry.minutes),
                            billable_sum, func.count())
                     .group_by(TimeEntry.subject_id, TimeEntry.subject_label))
    else:
        statement = (select(TimeEntry.work_date, TimeEntry.work_date, func.sum(TimeEntry.minutes),
                            billable_sum, func.count()).group_by(TimeEntry.work_date))
    rows = session.execute(statement.select_from(TimeEntry).where(*clauses)).all()
    items = [
        {"key": str(key) if key is not None else None,
         "label": (value.isoformat() if isinstance(value, date) else value) or "Unassigned",
         "minutes": int(minutes or 0), "billable_minutes": int(bill or 0), "entries": int(count)}
        for key, value, minutes, bill, count in rows
    ]
    items.sort(key=(lambda item: item["label"]) if group == "day" else (lambda item: -item["minutes"]))
    total = sum(item["minutes"] for item in items)
    billable = sum(item["billable_minutes"] for item in items)
    return {"group_by": group, "items": items, "total_minutes": total, "billable_minutes": billable,
            "people": len({item["key"] for item in items}) if group == "person" else None,
            "can_see_everyone": principal.can(APPROVE)}
