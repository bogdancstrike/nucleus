"""Seed checks for derived data: counters, scopes, caches, reports, automations, headcounts."""

from __future__ import annotations

from sqlalchemy import func, select

from src.models.business import Project, Task
from src.models.identity import User
from src.models.personal import Dashboard, SavedSearch
from src.seed.runner.checks.compile_drift import _unrunnable_automations, _unrunnable_reports
from src.seed.runner.checks.drift import _headcount_drift, _tags_out_of_step


def check_project_counters(session, problems: list[str], _orphans) -> None:
    # The denormalised project counters are only worth having if they are true.
    stale = session.execute(
        select(Project.code, Project.task_count, func.count(Task.id))
        .outerjoin(Task, Task.project_id == Project.id)
        .group_by(Project.id, Project.code, Project.task_count)
        .having(Project.task_count != func.count(Task.id))
    ).all()
    if stale:
        problems.append(f"projects.task_count: {len(stale)} projects disagree with their tasks")


def check_personas(session, problems: list[str], _orphans) -> None:
    # The five realm personas must exist, or a reviewer signs in to an empty app.
    from src.seed.identity import PERSONA_DOMAIN, PERSONAS

    for username, *_rest in PERSONAS:
        email = f"{username}@{PERSONA_DOMAIN}"
        if not session.scalar(select(func.count()).select_from(User).where(User.email == email)):
            problems.append(f"persona {email} is missing")


def check_scopes(session, problems: list[str], _orphans) -> None:
    # A scope the sharing model cannot express is a row nobody but its owner
    # can see and nobody at all can edit — and it fails silently, because
    # `sharing.visibility` simply has no branch for it. Reported here because
    # `--check` is where a database says what is wrong with it.
    from src.core.sharing import SCOPES
    from src.models.personal import Report

    for label, model in (
        ("dashboards", Dashboard), ("reports", Report),
        ("saved searches", SavedSearch),
    ):
        unknown = session.execute(
            select(model.scope, func.count())
            .where(model.scope.notin_(sorted(SCOPES)))
            .group_by(model.scope)
        ).all()
        for scope, count in unknown:
            problems.append(
                f"{count} {label} carry scope {scope}, which the sharing model "
                f"cannot express — allowed: {', '.join(sorted(SCOPES))}"
            )


def check_tags_cache(session, problems: list[str], _orphans) -> None:
    # The `tags` array is a *derived* cache of `tag_links` with exactly one
    # writer (`services/tags._resync`). A derived column is only a decision
    # while something asserts it; two stores for one fact is what it becomes
    # otherwise, which is how 44 tagged tasks and 28 tag links came to
    # disagree. `--sync-tags` is the repair this reports.
    problems.extend(_tags_out_of_step(session))


def check_reports(session, problems: list[str], _orphans) -> None:
    # A saved report whose definition the compiler would reject is a row that
    # looks fine in psql and fails the moment somebody opens `/reports`. Every
    # seeded report was one of these — the dimensions were drawn from a
    # literal list of column names no dataset declares — and nothing said so
    # until a screenshot showed "region cannot be grouped by".
    problems.extend(_unrunnable_reports(session))


def check_automations(session, problems: list[str], _orphans) -> None:
    # And the same class of fault in the automations, for the same reason:
    # a rule that cannot compile its condition reports quiet rather than
    # broken, which is the one thing a monitor must never do (§49).
    problems.extend(_unrunnable_automations(session))


def check_headcounts(session, problems: list[str], _orphans) -> None:
    # And a number that contradicts the directory it summarises: `headcount`
    # was drawn at random before the users existed, so Support stored 116 with
    # nobody assigned to it (§57).
    problems.extend(_headcount_drift(session))
