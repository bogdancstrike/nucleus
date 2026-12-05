"""What time can be booked against: the subject picker and one subject's totals."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, or_, select

from src.core.utils.pagination import parse_uuid
from src.models.decisions.timekeeping import TimeEntry
from src.services.decisions.timekeeping.common import APPROVE, TRACK
from src.services.decisions.timekeeping.entry_rows import serialize


def subjects(session, args, *, principal) -> dict[str, Any]:
    """What time can be booked against: my recent subjects, or a search."""
    principal.require(TRACK)
    from src.models.business import Project, Task, Ticket

    q = str(args.get("q") or "").strip()
    items: list[dict[str, Any]] = []
    if not q:
        recent = session.execute(
            select(TimeEntry.subject_type, TimeEntry.subject_id, TimeEntry.subject_label,
                   func.max(TimeEntry.created_at).label("last"))
            .where(TimeEntry.user_id == principal.user_id)
            .group_by(TimeEntry.subject_type, TimeEntry.subject_id, TimeEntry.subject_label)
            .order_by(func.max(TimeEntry.created_at).desc()).limit(8)
        ).all()
        items = [{"subject_type": kind, "subject_id": str(ident), "label": label, "recent": True}
                 for kind, ident, label, _last in recent]
        mine = session.scalars(
            select(Task).where(Task.assignee_id == principal.user_id, Task.deleted_at.is_(None),
                               Task.status.notin_(("DONE", "CANCELLED")))
            .order_by(Task.updated_at.desc()).limit(6)
        ).unique().all()
        seen = {item["subject_id"] for item in items}
        items += [{"subject_type": "task", "subject_id": str(task.id),
                   "label": f"{task.reference} · {task.title}", "recent": False}
                  for task in mine if str(task.id) not in seen]
        return {"items": items}
    like = f"%{q}%"
    for kind, model, label_cols in (("task", Task, (Task.reference, Task.title)),
                                    ("ticket", Ticket, (Ticket.reference, Ticket.subject)),
                                    ("project", Project, (Project.code, Project.name))):
        rows = session.scalars(
            select(model).where(model.deleted_at.is_(None), or_(*(col.ilike(like) for col in label_cols)))
            .order_by(model.updated_at.desc()).limit(6)
        ).unique().all()
        for row in rows:
            first, second = (getattr(row, col.key) for col in label_cols)
            items.append({"subject_type": kind, "subject_id": str(row.id), "label": f"{first} · {second}",
                          "recent": False})
    return {"items": items}


def on_subject(session, args, *, principal) -> dict[str, Any]:
    """The time on one task or ticket: total, mine, and the latest entries."""
    principal.require(TRACK)
    subject_type = str(args.get("subject_type") or "")
    subject_id = parse_uuid(args.get("subject_id"), field="subject_id")
    clauses = [TimeEntry.subject_type == subject_type, TimeEntry.subject_id == subject_id]
    if not principal.can(APPROVE):
        clauses.append(TimeEntry.user_id == principal.user_id)
    total = session.scalar(select(func.coalesce(func.sum(TimeEntry.minutes), 0)).where(*clauses)) or 0
    mine = session.scalar(select(func.coalesce(func.sum(TimeEntry.minutes), 0)).where(
        *clauses, TimeEntry.user_id == principal.user_id)) or 0
    latest = session.scalars(select(TimeEntry).where(*clauses)
                             .order_by(TimeEntry.work_date.desc(), TimeEntry.ended_at.desc().nullsfirst(),
                                       TimeEntry.created_at.desc()).limit(5)).unique().all()
    return {"total_minutes": int(total), "my_minutes": int(mine),
            "entries": [serialize(entry) for entry in latest]}
