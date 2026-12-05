"""The time report as a CSV download, same filters as the on-screen report."""

from __future__ import annotations

from sqlalchemy import func, select

from src.core.http.errors import ValidationError
from src.models.decisions.timekeeping import TimeEntry, Timesheet
from src.services.decisions.timekeeping.common import TRACK, week_start
from src.services.decisions.timekeeping.reports import _report_clauses


EXPORT_COLUMNS = (
    ("work_date", "Date"), ("person", "Person"), ("subject_type", "Kind"), ("subject", "Work item"),
    ("project", "Project"), ("customer", "Customer"), ("hours", "Hours"), ("minutes", "Minutes"),
    ("billable", "Billable"), ("note", "Note"), ("source", "Source"), ("timesheet", "Timesheet"),
)


def export(args, *, principal):
    """Time entries as CSV or XLSX, under exactly the report's filters."""
    principal.require(TRACK)
    from src.core.files import export as writer
    from src.core.data.db import session_scope
    from src.models.business import Customer, Project
    from src.models.identity import User

    fmt = writer.parse_format(args.get("format"))
    with session_scope() as session:
        clauses = _report_clauses(session, args, principal)
        count = session.scalar(select(func.count()).select_from(TimeEntry).where(*clauses)) or 0
        if count > writer.limit_for(fmt):
            raise ValidationError(f"{count} entries is more than one file holds; narrow the range.",
                                  details={"rows": count, "limit": writer.limit_for(fmt)})
        result = session.execute(
            select(TimeEntry, User.full_name, Project.name, Customer.name)
            .join(User, User.id == TimeEntry.user_id)
            .outerjoin(Project, Project.id == TimeEntry.project_id)
            .outerjoin(Customer, Customer.id == TimeEntry.customer_id)
            .where(*clauses)
            .order_by(TimeEntry.work_date, User.full_name)
        ).unique().all()
        weeks = {(entry.user_id, week_start(entry.work_date)) for entry, *_ in result}
        sheets = {
            (sheet.user_id, sheet.week_start): sheet.status
            for sheet in session.scalars(
                select(Timesheet).where(Timesheet.user_id.in_({user for user, _ in weeks}),
                                        Timesheet.week_start.in_({start for _, start in weeks}))
            ).unique()
        } if weeks else {}
        rows = [
            {"work_date": entry.work_date.isoformat(), "person": person,
             "subject_type": entry.subject_type, "subject": entry.subject_label,
             "project": project or "", "customer": customer or "",
             "hours": round(entry.minutes / 60, 2), "minutes": entry.minutes,
             "billable": "yes" if entry.billable else "no", "note": entry.note or "",
             "source": entry.source.title(),
             "timesheet": sheets.get((entry.user_id, week_start(entry.work_date)), "DRAFT").title()}
            for entry, person, project, customer in result
        ]
    columns = [writer.Column(name, label) for name, label in EXPORT_COLUMNS]
    return writer.response(iter(rows), columns, fmt=fmt, stem="time-entries")
