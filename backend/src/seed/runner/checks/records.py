"""Seed checks: orphaned references, export files and import runs."""

from __future__ import annotations

from sqlalchemy import select

from src.models.business import Order, Project, Task, Ticket
from src.models.content import Comment, EmailMessage, EmailThread, FileObject
from src.models.identity import Department, Team, User
from src.models.personal import (
    Dashboard,
    DashboardWidget,
    ResourceShare,
)
from src.models.platform import ActivityEntry, AuditLog, BackgroundJob


def check_orphans(session, problems: list[str], _orphans) -> None:
    _orphans("tasks.project_id", Task, Task.project_id, Project)
    _orphans("tasks.assignee_id", Task, Task.assignee_id, User)
    _orphans("projects.owner_id", Project, Project.owner_id, User)
    _orphans("tickets.assignee_id", Ticket, Ticket.assignee_id, User)
    _orphans("orders.owner_id", Order, Order.owner_id, User)
    _orphans("users.manager_id", User, User.manager_id, User)
    _orphans("departments.manager_id", Department, Department.manager_id, User)
    _orphans("teams.lead_id", Team, Team.lead_id, User)
    _orphans("files.owner_id", FileObject, FileObject.owner_id, User)
    _orphans("comments.author_id", Comment, Comment.author_id, User)
    _orphans("audit_logs.actor_id", AuditLog, AuditLog.actor_id, User)
    _orphans("activity.actor_id", ActivityEntry, ActivityEntry.actor_id, User)
    _orphans("jobs.initiated_by_id", BackgroundJob, BackgroundJob.initiated_by_id, User)
    _orphans("widgets.dashboard_id", DashboardWidget, DashboardWidget.dashboard_id, Dashboard)
    _orphans("messages.thread_id", EmailMessage, EmailMessage.thread_id, EmailThread)

    _orphans("resource_shares.user_id", ResourceShare, ResourceShare.user_id, User)


def check_exports(session, problems: list[str], _orphans) -> None:
    # An export must not claim a file. Every one of these was true on this
    # installation before `--sync-exports` existed: three SUCCEEDED exports
    # named `exports/JOB-00000N.csv` for bytes nobody had written, and their
    # `result.rows` was a progress counter over a `total_units` drawn at
    # random — so a "finished" export reported 184,203 of 250,000 rows in a
    # file that did not exist (§30).
    claiming = [
        row
        for row in session.scalars(select(BackgroundJob).where(BackgroundJob.kind == "EXPORT"))
    ]
    for row in claiming:
        payload = row.payload or {}
        result = row.result or {}
        if not payload.get("resource_type"):
            problems.append(f"{row.reference}: export names no dataset it can be run against")
        if (
            row.status == "SUCCEEDED"
            and not result.get("artifact")
            # A discarded or expired export legitimately has no file, and says
            # which. Without this the check called every one of them broken —
            # found by the end-to-end suite, which discards what it creates.
            and not result.get("artifact_removed")
        ):
            problems.append(f"{row.reference}: a finished export with no file")
        if row.status != "SUCCEEDED" and result.get("artifact"):
            problems.append(f"{row.reference}: an unfinished export claiming a file")
        if row.processed_units > row.total_units:
            problems.append(
                f"{row.reference}: {row.processed_units} of {row.total_units} units processed"
            )
        if row.status == "SUCCEEDED" and row.processed_units != row.total_units:
            problems.append(f"{row.reference}: finished without processing every unit")
        if row.status in ("FAILED", "RETRYING") and not row.failed_units:
            problems.append(f"{row.reference}: a failed export that failed nothing")
