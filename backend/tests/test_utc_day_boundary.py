"""A day is a UTC day, on the server and in the tests.

Two tests broke at 00:20 EET (22:20 UTC): they built "today" from the host's
local date, one day ahead of the UTC day the services count in. These pin the
clock to late evening UTC with the process in a zone already into the next
day, and guard against the local date creeping back in.
"""

from __future__ import annotations

import re
import time
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy import select

from src.services.work import sprints, task_templates
from src.services.work.sprints import sprint_charts
from tests.personas import PREFIX, sign_in

LATE = datetime(2026, 12, 5, 23, 30, tzinfo=UTC)  # 6 December already, east of UTC+0:30
LOCAL_DAY = re.compile(r"\bdate\.today\(\)|\bdatetime\.(?:now|today|utcnow)\(\)")


@pytest.fixture
def ahead_of_utc(monkeypatch):
    """The process in UTC+14, where it is the next day long before UTC."""
    monkeypatch.setenv("TZ", "Pacific/Kiritimati")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def test_no_code_or_test_reads_the_local_date():
    root = Path(__file__).resolve().parents[1]
    hits = [
        f"{path.relative_to(root)}:{n}"
        for folder in ("src", "tests")
        for path in sorted((root / folder).rglob("*.py"))
        if path.name != Path(__file__).name
        for n, line in enumerate(path.read_text().splitlines(), 1)
        if LOCAL_DAY.search(line)
    ]
    assert hits == [], "use src.core.utils.clock.now() (UTC): " + ", ".join(hits)


def test_a_sprint_starting_on_the_utc_day_burns_down_today_late_in_the_evening(ahead_of_utc, monkeypatch):
    monkeypatch.setattr(sprint_charts, "now", lambda: LATE)
    row = SimpleNamespace(id=uuid4(), start_date=LATE.date(), end_date=LATE.date() + timedelta(days=13),
                          committed_points=Decimal("16"), completed_at=None, state="ACTIVE")
    task = SimpleNamespace(story_points=Decimal("16"), status="TODO")
    monkeypatch.setattr(sprint_charts, "_scope", lambda session, ident: [task])
    session = SimpleNamespace(scalars=lambda statement: SimpleNamespace(all=lambda: []))

    burn = sprints.burndown(session, row)
    assert burn["days"][0] == "2026-12-05"
    assert burn["actual"][0] == 16 and burn["actual"][1] is None


@pytest.mark.database
def test_a_recurrence_ending_today_stops_after_todays_run_late_in_the_evening(client, monkeypatch, ahead_of_utc):
    from src.core.data.db import session_scope
    from src.models.work.templates import TaskRecurrence

    headers = sign_in(monkeypatch, "admin")
    made = client.post(f"{PREFIX}/api/records/task", json={"title": "Boundary recurrence"}, headers=headers)
    task_id = made.get_json()["id"]
    assert client.put(f"{PREFIX}/api/tasks/{task_id}/recurrence", json={"frequency": "DAILY"},
                      headers=headers).status_code == 200
    with session_scope() as session:
        rule = session.scalars(select(TaskRecurrence).where(TaskRecurrence.task_id == task_id)).one()
        rule.next_run_at, rule.until = LATE - timedelta(hours=1), LATE.date()

    with session_scope() as session:
        task_templates.run_recurrences(session, LATE)

    with session_scope() as session:
        rule = session.scalars(select(TaskRecurrence).where(TaskRecurrence.task_id == task_id)).one()
        assert rule.occurrences == 1 and rule.active is False and rule.next_run_at is None
