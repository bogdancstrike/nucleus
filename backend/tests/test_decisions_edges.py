"""Decisions edges: access groups, withdrawn ids, form targets, SLA clocks and the time grid's own entries."""

from __future__ import annotations

from datetime import date, datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy import select

from src.core.utils import clock
from src.core.data.db import session_scope
from src.core.http.errors import ConflictError, ValidationError
from src.services.decisions.approval_kinds.approved_changes import _apply_change
from src.services.decisions.approvals.withdrawal import as_uuid
from src.services.decisions.forms import field_checks
from src.services.decisions.sla.ticket_view import _clock
from src.services.records import explorer
from tests.patching import patch_package
from tests.personas import principal


def test_small_decision_helpers_answer_their_edge_cases(monkeypatch):
    assert as_uuid("not-an-id") is None and as_uuid(uuid4()) is not None
    assert _apply_change(None, None, approved=False, principal=None, comment="") is None
    assert _clock(None, None, None, datetime.now(timezone.utc), False) is None
    with pytest.raises(ValidationError, match="Forms cannot create"):
        field_checks._writable("unicorn")
    with pytest.raises(ValidationError, match="At most"):
        field_checks._checked_fields("ticket", [{}] * (field_checks.MAX_FIELDS + 1))
    patch_package(monkeypatch, explorer, "resources", lambda: {})
    assert field_checks.targets_catalogue() == []


@pytest.mark.database
def test_an_approved_access_request_revives_a_deleted_group_and_adds_the_permission():
    from src.models.identity import Group
    from src.services.decisions.approval_kinds.access_requests import _access_group

    with session_scope() as session:
        session.add(Group(name="Access: probe", slug="access-coverage-probe", kind="GOVERNANCE",
                          permissions=[], deleted_at=datetime.now(timezone.utc)))
        session.flush()
        group = _access_group(session, "coverage.probe")
        assert group.deleted_at is None and group.permissions == ["coverage.probe"]


@pytest.mark.database
def test_a_ticket_without_a_stored_clock_has_one_computed_on_read(app):
    from src.models.business import Ticket
    from src.models.decisions.sla import TicketSla
    from src.services.decisions.sla.ticket_view import for_ticket

    with session_scope() as session:
        ticket = session.scalars(select(Ticket).where(Ticket.deleted_at.is_(None))).first()
        for state in session.scalars(select(TicketSla).where(TicketSla.ticket_id == ticket.id)):
            session.delete(state)
        session.flush()
        assert isinstance(for_ticket(session, ticket.id, principal=principal(app, "admin")), dict)


@pytest.mark.database
def test_a_grid_cell_clears_duplicate_entries_and_refuses_while_a_timer_runs(app):
    from src.models.business import Task
    from src.models.decisions.timekeeping import TimeEntry
    from src.services.decisions.timekeeping.cell_writes import set_cell

    admin = principal(app, "admin")
    today = clock.now().date()
    with session_scope() as session:
        task = session.scalars(select(Task).where(Task.deleted_at.is_(None))).first()
        cell = {"subject_type": "task", "subject_id": str(task.id), "date": today.isoformat()}
        set_cell(session, {**cell, "minutes": 30}, principal=admin)
        session.add(TimeEntry(user_id=admin.user_id, subject_type="task", subject_id=task.id, work_date=today,
                              minutes=15, source="GRID"))
        session.flush()
        set_cell(session, {**cell, "minutes": 0}, principal=admin)
        assert not session.scalars(select(TimeEntry).where(
            TimeEntry.user_id == admin.user_id, TimeEntry.subject_id == task.id, TimeEntry.work_date == today,
            TimeEntry.source == "GRID")).all()
        session.add(TimeEntry(user_id=admin.user_id, subject_type="task", subject_id=task.id, work_date=today,
                              minutes=0, source="TIMER", started_at=datetime.now(timezone.utc)))
        session.flush()
        with pytest.raises(ConflictError, match="timer is running"):
            set_cell(session, {**cell, "minutes": 60}, principal=admin)
        session.rollback()


@pytest.mark.database
def test_calendar_comments_are_gated_by_the_calendar_and_labelled_by_the_event(app):
    from src.models.business import CalendarEvent
    from src.services.collaboration.comments.targets import COMMENTABLE

    target = COMMENTABLE["calendar_event"]
    with session_scope() as session:
        event = session.scalars(select(CalendarEvent).where(CalendarEvent.deleted_at.is_(None))).first()
        target.authorise(session, event.id, principal(app, "admin"))
        assert target.label(session, event.id) == event.title
        missing = uuid4()
        assert target.label(session, missing) == str(missing)


@pytest.mark.database
def test_marking_a_blank_category_read_is_refused(app):
    from src.services.collaboration.notifications.delivery import mark_all_read

    with session_scope() as session:
        with pytest.raises(ValidationError, match="category must not be empty"):
            mark_all_read(session, principal(app, "admin").user_id, category=" , ")
        assert isinstance(mark_all_read(session, principal(app, "admin").user_id, category="system"), dict)
