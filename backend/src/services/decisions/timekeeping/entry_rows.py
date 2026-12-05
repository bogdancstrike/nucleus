"""A time entry as the client sees it, and the subject it is booked against."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import iso, now
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.models.decisions.timekeeping import TimeEntry


SUBJECT_TYPES = ("task", "ticket", "project")


def subject_info(session, subject_type: str, subject_id: Any) -> dict[str, Any]:
    """Label, link, project and customer of what time is booked against."""
    from src.models.business import Project, Task, Ticket

    if subject_type not in SUBJECT_TYPES:
        raise ValidationError(
            f"Time is booked against a task, a ticket or a project, not {subject_type!r}.",
            details={"field": "subject_type", "allowed": SUBJECT_TYPES},
        )
    ident = parse_uuid(subject_id, field="subject_id")
    model = {"task": Task, "ticket": Ticket, "project": Project}[subject_type]
    row = session.get(model, ident)
    if row is None or getattr(row, "deleted_at", None) is not None:
        raise ValidationError(f"That {subject_type} does not exist.", details={"field": "subject_id"})
    if subject_type == "task":
        project = session.get(Project, row.project_id) if row.project_id else None
        return {"label": f"{row.reference} · {row.title}", "project_id": row.project_id,
                "customer_id": project.customer_id if project else None, "link": f"/tasks/{row.id}",
                "project_label": project.name if project else None}
    if subject_type == "ticket":
        project = session.get(Project, row.project_id) if row.project_id else None
        return {"label": f"{row.reference} · {row.subject}", "project_id": row.project_id,
                "customer_id": row.customer_id, "link": f"/tickets/{row.id}",
                "project_label": project.name if project else None}
    return {"label": f"{row.code} · {row.name}", "project_id": row.id,
            "customer_id": row.customer_id, "link": f"/projects/{row.id}", "project_label": row.name}


def _link(entry: TimeEntry) -> str | None:
    if not entry.subject_id:
        return None
    return {"task": "/tasks/", "ticket": "/tickets/", "project": "/projects/"}.get(
        entry.subject_type, "/"
    ) + str(entry.subject_id)


def serialize(entry: TimeEntry, *, moment=None) -> dict[str, Any]:
    moment = moment or now()
    running = entry.ended_at is None and entry.source == "TIMER"
    elapsed = int((moment - entry.started_at).total_seconds()) if running and entry.started_at else None
    return {
        "id": str(entry.id),
        "user_id": str(entry.user_id),
        "user_name": entry.user.full_name if entry.user else None,
        "subject_type": entry.subject_type,
        "subject_id": str(entry.subject_id) if entry.subject_id else None,
        "subject_label": entry.subject_label,
        "link": _link(entry),
        "project_id": str(entry.project_id) if entry.project_id else None,
        "customer_id": str(entry.customer_id) if entry.customer_id else None,
        "work_date": entry.work_date.isoformat() if entry.work_date else None,
        "started_at": iso(entry.started_at),
        "ended_at": iso(entry.ended_at),
        "minutes": entry.minutes if not running else max(0, (elapsed or 0) // 60),
        "elapsed_seconds": elapsed,
        "running": running,
        "note": entry.note or "",
        "billable": entry.billable,
        "source": entry.source,
    }
