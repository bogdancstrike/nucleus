"""Shared fixtures and helpers for the time tracking tests."""

from __future__ import annotations

from datetime import date

import pytest
from sqlalchemy import select

from src.config import Config
from src.core.data.db import session_scope
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


TIME = f"{PREFIX}/api/time"


#: A week nobody's seeded time is in, and before the range the e2e timesheet
#: spec draws from (2000 onwards), so a submitted sheet never collides.
WEEK = date(1999, 3, 1)


@pytest.fixture()
def as_(monkeypatch):
    roles = {"admin": "administrator", "manager": "manager", "operator": "operator",
             "analyst": "analyst", "user": "user"}

    def claims(token):
        name = token.split("-", 1)[1]
        return persona_claims(name, roles[name], sid=f"time-{name}")

    monkeypatch.setattr("src.core.auth.tokens.verify_token", claims)
    return lambda name: {"Authorization": f"Bearer time-{name}"}


@pytest.fixture(autouse=True)
def _no_running_timer():
    """A timer left running by a person using the demo must not decide a test."""
    from src.models.decisions.timekeeping import TimeEntry

    with session_scope() as session:
        for entry in session.scalars(select(TimeEntry).where(TimeEntry.ended_at.is_(None),
                                                             TimeEntry.source == "TIMER")).all():
            if entry.user and entry.user.username in ("operator", "analyst"):
                session.delete(entry)
    yield


def _ids():
    from src.models.business import Project, Task, Ticket

    with session_scope() as session:
        task = session.scalars(select(Task).where(Task.deleted_at.is_(None), Task.project_id.is_not(None))).first()
        ticket = session.scalars(select(Ticket).where(Ticket.deleted_at.is_(None))).first()
        project = session.scalars(select(Project).where(Project.deleted_at.is_(None))).first()
        return str(task.id), str(ticket.id), str(project.id)
