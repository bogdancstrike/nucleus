"""Seeding watchers, WIP limits and task templates."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from sqlalchemy import func, select

from src.core.utils.clock import now
from src.models.business import Task
from src.models.work.planning import TaskWatcher
from src.models.work.templates import TaskLaneSetting, TaskTemplate
from src.seed.planning.templates import TEMPLATES


def _watchers(s) -> None:
    """Who watches the epics and the running sprint."""
    session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope = (
        s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope,
    )
    if admin is not None:
        for row in scope[:4]:
            session.add(TaskWatcher(task_id=row.id, user_id=admin.id, created_at=now() - timedelta(days=2)))
            counts["watchers"] += 1

    for epic in epics:
        children = [row for row in work if row.epic_id == epic.id]
        if children:
            epic.progress = round(100 * sum(1 for row in children if row.status == "DONE") / len(children))
    session.flush()

    s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope = (
        session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope,
    )


def _wip_limits(s) -> None:
    """WIP limits: one lane over its limit, so the warning is seen."""
    session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope = (
        s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope,
    )
    # ── WIP limits: one lane over its limit, so the warning is seen ──
    counted = dict(session.execute(
        select(Task.status, func.count()).where(Task.deleted_at.is_(None)).group_by(Task.status)
    ).all())
    for status, slack in (("IN_PROGRESS", 10), ("IN_REVIEW", -3), ("BLOCKED", 5)):
        session.merge(TaskLaneSetting(status=status, wip_limit=max(1, counted.get(status, 0) + slack), updated_at=now()))

    s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope = (
        session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope,
    )


def _templates(s) -> None:
    """Task templates."""
    session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope = (
        s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope,
    )
    # ── templates ──
    for spec in TEMPLATES:
        session.add(TaskTemplate(
            name=spec["name"], title=spec["title"], description=spec["description"], kind=spec["kind"],
            priority=spec["priority"], estimate_hours=Decimal(spec["estimate_hours"]),
            story_points=Decimal(spec["story_points"]) if spec["story_points"] else None,
            checklist=[{"text": text, "done": False} for text in spec["checklist"]],
            cover_color=spec["cover_color"], due_in_days=spec["due_in_days"],
            usage_count=rng.randint(2, 30), owner_id=admin.id if admin else None,
        ))
        counts["templates"] += 1

    s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope = (
        session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope,
    )
