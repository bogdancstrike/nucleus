"""Brief sources for work waiting on this person: notices, SLAs, tasks, invitations.

Each source takes the `Brief` and adds at most a line or three to it. A source
whose feature the person cannot see adds nothing; one whose service refuses
(an `ApiError`) is skipped rather than failing the whole brief.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import func, select

from src.core.utils.clock import iso
from src.core.http.errors import ApiError
from src.services.ai.brief.brief_items import Brief, plural

_OPEN_TASK = ("DONE", "CANCELLED")


_CLOSED_TICKET = ("RESOLVED", "CLOSED")


def _task_rows(session, principal, *clauses, limit: int = 3):
    """How many open tasks match, and the first few by due date."""
    from src.models.business import Task

    base = select(Task).where(Task.status.notin_(_OPEN_TASK), *clauses)
    count = session.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = session.scalars(base.order_by(Task.due_date.asc().nullslast()).limit(limit)).all()
    return count, rows


def _task_example(task) -> dict[str, Any]:
    return {"label": f"{task.reference} {task.title}", "link": f"/tasks/{task.id}",
            "priority": task.priority, "due": iso(task.due_date)}


def acknowledgements(brief: Brief) -> None:
    """Notices that need agreeing to: somebody else is waiting on it."""
    from src.services.collaboration import announcements

    try:
        feed = announcements.feed(brief.session, {}, principal=brief.principal)
    except ApiError:
        return
    pending = [n for n in feed.get("items", [])
               if n.get("requires_acknowledgement") and not n.get("acknowledged_at")]
    brief.add("acknowledgements", len(pending), f"{plural(len(pending), 'notice')} to agree to",
              "/announcements", 90,
              [{"label": n.get("title", ""), "link": "/announcements"} for n in pending[:3]])


def sla(brief: Brief) -> None:
    """Tickets assigned to this person at or near their SLA."""
    from src.models.business import Ticket

    if not brief.principal.can("records.view"):
        return
    breached = select(Ticket).where(
        Ticket.assignee_id == brief.me, Ticket.status.notin_(_CLOSED_TICKET),
        (Ticket.sla_breached.is_(True)) | (Ticket.due_at < brief.moment + timedelta(hours=24)),
    )
    n = brief.session.scalar(select(func.count()).select_from(breached.subquery())) or 0
    rows = brief.session.scalars(breached.order_by(Ticket.due_at.asc().nullslast()).limit(3)).all()
    brief.add("sla", n, f"{plural(n, 'ticket')} at or past SLA", "/tickets?mine=1", 88,
              [{"label": f"{t.reference} {t.subject}", "link": f"/tickets/{t.id}", "due": iso(t.due_at)}
               for t in rows], rows[0].due_at if rows else None)


def tasks(brief: Brief) -> None:
    """Overdue tasks, tasks due within two days, and tasks waiting for review."""
    from src.models.business import Task

    if not brief.principal.can("tasks.view"):
        return
    session, principal, me, moment = brief.session, brief.principal, brief.me, brief.moment
    n, rows = _task_rows(session, principal, Task.assignee_id == me, Task.due_date < moment)
    brief.add("overdue", n, f"{plural(n, 'task')} past due", "/tasks?mine=1", 85,
              [_task_example(t) for t in rows], rows[0].due_date if rows else None)
    n, rows = _task_rows(session, principal, Task.assignee_id == me, Task.due_date >= moment,
                         Task.due_date < moment + timedelta(days=2))
    brief.add("due_soon", n, f"{plural(n, 'task')} due in the next two days", "/tasks?mine=1", 70,
              [_task_example(t) for t in rows], rows[0].due_date if rows else None)
    n, rows = _task_rows(session, principal, Task.requester_id == me, Task.status == "IN_REVIEW")
    brief.add("approvals", n, f"{plural(n, 'task')} waiting for your review", "/tasks", 75,
              [_task_example(t) for t in rows])


def invitations(brief: Brief) -> None:
    """Calendar invitations in the coming week that still need an answer."""
    from src.services.work import calendar

    if not brief.principal.can("calendar.view"):
        return
    window_args = {"from": iso(brief.moment), "to": iso(brief.moment + timedelta(days=7)), "mine": "1"}
    try:
        window = calendar.window(brief.session, window_args, principal=brief.principal)
    except ApiError:
        return
    asked = [o for o in window["items"] if o.get("my_response") == "NEEDS_ACTION"]
    link = "/calendar?view=agenda&mine=1"
    brief.add("invitations", len(asked), f"{plural(len(asked), 'invitation')} to answer", link, 65,
              [{"label": o.get("title", ""), "link": link, "due": o.get("starts_at")} for o in asked[:3]],
              asked[0]["starts_at"] if asked else None)
