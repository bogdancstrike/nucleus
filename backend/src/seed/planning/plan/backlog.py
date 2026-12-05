"""Seeding the backlog and the timeline's dates and dependencies."""

from __future__ import annotations

from datetime import timedelta

from src.models.work.planning import TaskDependency
from src.seed.planning.templates import MILESTONES
from src.seed.planning.dates import _at, _day


def _backlog_and_timeline(s) -> None:
    """The backlog, milestones and a dependency chain."""
    session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope = (
        s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope,
    )
    # ── the backlog: what is left, ranked, scheduled further out ──
    for rank, row in enumerate(sorted(pool, key=lambda item: (item.priority != "CRITICAL", item.priority != "HIGH", item.reference)), start=1):
        row.backlog_rank = rank * 1024.0
        row.start_date = _at(today + timedelta(days=14 + rank * 2))
        row.due_date = row.start_date + timedelta(days=rng.randint(3, 10))

    # ── milestones and a dependency chain on the timeline ──
    for m_index, title in enumerate(MILESTONES[: 2 if p_index else 3]):
        day = today + timedelta(days=12 + m_index * 25)
        make(**base, title=title, kind="TASK", status="NEW", priority="HIGH", is_milestone=True,
             start_date=_at(day), due_date=_at(day), progress=0, logged_hours=0,
             assignee_id=project.owner_id, epic_id=epics[m_index % len(epics)].id,
             created_at=_at(today - timedelta(days=30)))
        counts["milestones"] += 1

    chain_rows = sorted(
        [row for row in work if row.status != "DONE" and row.start_date is not None and row.due_date is not None],
        key=lambda item: item.start_date,
    )[:10]
    for left, right in zip(chain_rows, chain_rows[1:]):
        if rng.random() < 0.25:
            continue
        gap = (_day(left.due_date) - _day(right.start_date)).days + 1
        if gap > 0 and rng.random() < 0.85:
            right.start_date = right.start_date + timedelta(days=gap)
            right.due_date = right.due_date + timedelta(days=gap)
        session.add(TaskDependency(predecessor_id=left.id, successor_id=right.id, kind="FS",
                                   lag_days=0, created_by_id=admin.id if admin else None))
        counts["dependencies"] += 1

    s.session, s.rng, s.today, s.make, s.counts, s.admin, s.epic_cycle, s.projects, s.p_index, s.project, s.people, s.base, s.epics, s.extra, s.work, s.pool, s.scope = (
        session, rng, today, make, counts, admin, epic_cycle, projects, p_index, project, people, base, epics, extra, work, pool, scope,
    )
