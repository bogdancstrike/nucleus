"""Work planning (§18): the timeline, sprints, backlog, templates, recurrence: task page next."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select

from tests.work_planning_support import (  # noqa: F401
    PREFIX,
    _as,
    _day,
    _task,
    pytestmark,
)


def test_a_recurring_task_makes_its_next_copy_when_due(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.business import Task
    from src.models.work.templates import TaskRecurrence

    headers = _as(monkeypatch)
    source = _task(client, headers, "Recurring report", start_date=_day(-3), due_date=_day(-2),
                   checklist=[{"text": "Collect", "done": True}])
    url = f"{PREFIX}/api/tasks/{source['id']}/recurrence"
    assert client.get(url, headers=headers).get_json()["recurrence"] is None
    for bad in ({"frequency": "HOURLY"}, {"interval": 0}, {"interval": "x"}, {"unit": "YEAR"},
                {"weekdays": [9]}, {"frequency": "MONTHLY", "month_day": 40}, {"frequency": "MONTHLY", "month_day": "x"}):
        assert client.put(url, headers=headers, json=bad).status_code == 400, bad
    rule = client.put(url, headers=headers, json={"frequency": "WEEKLY", "weekdays": [0, 3]}).get_json()["recurrence"]
    assert rule["summary"] == "Every week on Mon, Thu"
    for spec, text in (
        ({"frequency": "DAILY", "interval": 2}, "Every 2 days"),
        ({"frequency": "MONTHLY", "month_day": 15}, "Every month on day 15"),
        ({"frequency": "CUSTOM", "interval": 3, "unit": "WEEK", "until": _day(200)}, "Every 3 weeks"),
        ({"frequency": "DAILY"}, "Every day"),
    ):
        got = client.put(url, headers=headers, json=spec).get_json()["recurrence"]
        assert got["summary"].startswith(text), got

    # Pretend the rule came due yesterday, then run the scheduler.
    with session_scope() as session:
        row = session.scalars(select(TaskRecurrence).where(TaskRecurrence.task_id == source["id"])).one()
        row.next_run_at = datetime.now(timezone.utc) - timedelta(days=1)
    ran = client.post(f"{PREFIX}/api/work/scheduler/run", headers=headers)
    assert ran.status_code == 200, ran.get_data(as_text=True)
    created = ran.get_json()["results"]["work.recurring-tasks"]["created"]
    assert len(created) >= 1
    with session_scope() as session:
        copy = session.scalars(select(Task).where(Task.reference == created[0])).unique().one()
        assert copy.title == "Recurring report" and copy.status == "NEW"
        assert copy.checklist == [{"text": "Collect", "done": False}]
        assert copy.recurrence_id is not None
    detail = client.get(url, headers=headers).get_json()["recurrence"]
    assert detail["occurrences"] >= 1
    assert datetime.fromisoformat(detail["next_run_at"]) > datetime.now(timezone.utc)

    assert client.delete(url, headers=headers).get_json()["recurrence"] is None


def test_next_occurrence_arithmetic():
    from types import SimpleNamespace

    from src.services.work.task_templates import next_after

    monday = datetime(2026, 11, 9, 6, tzinfo=timezone.utc)

    def rule(**kw):
        base = dict(frequency="DAILY", interval=1, unit="DAY", weekdays=None, month_day=None, until=None)
        return SimpleNamespace(**(base | kw))

    assert next_after(rule(), monday).date() == date(2026, 11, 10)
    assert next_after(rule(frequency="WEEKLY", weekdays=[2]), monday).date() == date(2026, 11, 11)
    assert next_after(rule(frequency="WEEKLY", weekdays=[0], interval=2), monday).date() == date(2026, 11, 23)
    assert next_after(rule(frequency="MONTHLY", month_day=31), monday).date() == date(2026, 11, 30)
    assert next_after(rule(frequency="MONTHLY", month_day=5), monday).date() == date(2026, 12, 5)
    assert next_after(rule(frequency="MONTHLY", month_day=5, interval=2), datetime(2026, 12, 5, tzinfo=timezone.utc)).date() == date(2027, 2, 5)
    assert next_after(rule(frequency="CUSTOM", interval=2, unit="WEEK"), monday).date() == date(2026, 11, 23)
    assert next_after(rule(until=date(2026, 11, 9)), monday) is None


def test_critical_path_arithmetic():
    from src.services.work.timeline import critical_path

    d = date(2026, 1, 1)
    spans = {
        "a": (d, d + timedelta(days=2)),
        "b": (d + timedelta(days=3), d + timedelta(days=9)),
        "c": (d + timedelta(days=3), d + timedelta(days=4)),
        "e": (d + timedelta(days=10), d + timedelta(days=11)),
        "lone": (d, d),
    }
    links = [("a", "b", 0), ("a", "c", 0), ("b", "e", 0), ("c", "e", 0)]
    assert critical_path(spans, links) == {"a", "b", "e"}
    assert critical_path(spans, []) == set()
    assert critical_path(spans, [("a", "b", 0), ("b", "a", 0)]) == set()


def test_the_seed_plans_work_and_runs_twice_without_duplicating(engine):
    """Run inside one transaction that is rolled back, on a plan wiped first."""
    from sqlalchemy import delete, func
    from sqlalchemy.orm import Session

    from src.models.work.planning import Sprint, SprintSnapshot
    from src.models.work.templates import TaskTemplate
    from src.seed import planning

    with Session(engine) as session:
        session.execute(delete(SprintSnapshot))
        session.execute(delete(Sprint))
        made = planning.populate(session)
        assert made["sprints"] >= 6 and made["epics"] >= 2 and made["dependencies"] > 0
        assert made["templates"] == len(planning.TEMPLATES) and made["recurrences"] == len(planning.RECURRING)
        states = dict(session.execute(select(Sprint.state, func.count()).group_by(Sprint.state)).all())
        assert states["ACTIVE"] >= 1 and states["COMPLETED"] >= 4 and states["PLANNED"] >= 1
        assert session.scalar(select(func.count()).select_from(SprintSnapshot)) > 0
        templates = session.scalar(select(func.count()).select_from(TaskTemplate))
        again = planning.populate(session)
        assert "sprints" not in again
        assert session.scalar(select(func.count()).select_from(TaskTemplate)) == templates
        session.rollback()
