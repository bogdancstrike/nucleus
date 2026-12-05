"""Time entries: list, create, change, delete."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.utils.clock import now
from src.core.utils.pagination import envelope, parse_page, parse_uuid
from src.models.decisions.timekeeping import TimeEntry
from src.services.decisions.timekeeping.common import APPROVE, TRACK, _day, _person_for
from src.services.decisions.timekeeping.entry_rows import serialize


def listing(session, args, *, principal) -> dict[str, Any]:
    principal.require(TRACK)
    page = parse_page(args, default_sort="work_date")
    clauses = []
    if args.get("user_id") == "all":
        principal.require(APPROVE)
    else:
        clauses.append(TimeEntry.user_id == _person_for(session, principal, args.get("user_id")))
    if args.get("from"):
        clauses.append(TimeEntry.work_date >= _day(args.get("from"), field="from"))
    if args.get("to"):
        clauses.append(TimeEntry.work_date <= _day(args.get("to"), field="to"))
    if args.get("subject_type"):
        clauses.append(TimeEntry.subject_type == str(args.get("subject_type")))
    if args.get("subject_id"):
        clauses.append(TimeEntry.subject_id == parse_uuid(args.get("subject_id"), field="subject_id"))
    if args.get("billable") in ("true", "false"):
        clauses.append(TimeEntry.billable.is_(args.get("billable") == "true"))
    total = session.scalar(select(func.count()).select_from(TimeEntry).where(*clauses)) or 0
    minutes = session.scalar(select(func.coalesce(func.sum(TimeEntry.minutes), 0)).where(*clauses)) or 0
    order = TimeEntry.work_date.asc() if page.order == "asc" else TimeEntry.work_date.desc()
    rows = session.scalars(
        select(TimeEntry).where(*clauses).order_by(order, TimeEntry.started_at.desc().nullslast(),
                                                   TimeEntry.created_at.desc())
        .offset(page.offset).limit(page.page_size)
    ).unique().all()
    moment = now()
    return envelope([serialize(row, moment=moment) for row in rows], int(total), page,
                    total_minutes=int(minutes))
