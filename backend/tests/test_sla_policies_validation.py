"""SLA policies: business hours, first match wins, pauses, escalations: sla policies validation."""

from __future__ import annotations

from datetime import timedelta

import pytest
from sqlalchemy import select

from src.core.utils.clock import now
from src.core.data.db import session_scope
from src.services.decisions import sla
from tests.sla_policies_support import SLA, _open_ticket, as_, restore_clocks  # noqa: F401


@pytest.mark.database
def test_waiting_on_the_customer_pauses_the_clock_and_escalations_fire_once(client, as_, restore_clocks):
    from src.models.business import Ticket
    from src.models.decisions.sla import TicketSla

    ticket_id, priority, customer_id = _open_ticket()
    made = client.post(f"{SLA}/policies", json={
        "name": "Test pause", "conditions": {"categories": ["BUG"], "customer_ids": [customer_id]},
        "targets": {priority: {"first_response": 1, "resolution": 2}},
        "pause_statuses": ["WAITING_CUSTOMER"],
        "escalations": [{"at_percent": 50, "action": "NOTIFY", "target": "manager"},
                        {"at_percent": 60, "action": "ASSIGN", "target": "assignee"},
                        {"at_percent": 100, "action": "RAISE_PRIORITY"}]}, headers=as_("admin")).json
    ids = [item["id"] for item in client.get(f"{SLA}/policies", headers=as_("admin")).json["items"]]
    client.put(f"{SLA}/policies/order", json={"ids": [made["id"]] + [i for i in ids if i != made["id"]]},
               headers=as_("admin"))

    from src.models.decisions.sla import SlaPolicy

    with session_scope() as session:
        # In force for a day, so a two-minute target is long gone.
        session.get(SlaPolicy, made["id"]).created_at = now() - timedelta(days=1)
        session.flush()
        ticket = session.get(Ticket, ticket_id)
        original = (ticket.status, ticket.priority)
        state = sla.compute(session, ticket)
        assert state.policy_id is not None and ticket.sla_breached is True
        # Escalations fired on compute, once each.
        assert set(state.escalations_fired) == {0, 1, 2}
        assert sla._escalate(session, ticket, state, state.policy, now()) == []

        ticket.status = "WAITING_CUSTOMER"
        state = sla.compute(session, ticket)
        assert state.paused_since is not None
        ticket.status = "OPEN"
        state = sla.compute(session, ticket)
        assert state.paused_since is None and state.paused_minutes >= 0
        ticket.status, ticket.priority = original
        session.flush()
        assert session.scalars(select(TicketSla).where(TicketSla.ticket_id == ticket.id)).first()

    client.delete(f"{SLA}/policies/{made['id']}", headers=as_("admin"))


@pytest.mark.database
@pytest.mark.parametrize("payload", [
    {"name": ""},
    {"name": "Test", "conditions": {"mood": ["x"]}},
    {"name": "Test", "conditions": {"segments": ["HUGE"]}},
    {"name": "Test", "conditions": "all"},
    {"name": "Test", "targets": {"URGENT": {"resolution": 5}}},
    {"name": "Test", "targets": {"HIGH": {"first_response": 90, "resolution": 30}}},
    {"name": "Test", "targets": {"HIGH": {"resolution": -3}}},
    {"name": "Test", "targets": {"HIGH": {"resolution": "soon"}}},
    {"name": "Test", "calendar_id": "11111111-1111-1111-1111-111111111111"},
    {"name": "Test", "pause_statuses": ["RESOLVED"]},
    {"name": "Test", "escalations": [{"at_percent": 50, "action": "PANIC"}]},
    {"name": "Test", "escalations": [{"at_percent": "half", "action": "NOTIFY"}]},
    {"name": "Test", "escalations": [{"at_percent": 0, "action": "NOTIFY"}]},
    {"name": "Test", "escalations": [{"at_percent": 50, "action": "NOTIFY", "target": "boss"}]},
])
def test_a_policy_that_cannot_work_is_refused(client, as_, payload):
    assert client.post(f"{SLA}/policies", json=payload, headers=as_("admin")).status_code == 400


@pytest.mark.database
@pytest.mark.parametrize("payload", [
    {"name": ""},
    {"name": "Test", "timezone": "Mars/Olympus", "hours": {"mon": [["09:00", "17:00"]]}},
    {"name": "Test", "hours": {}},
    {"name": "Test", "hours": {"mon": [["nine", "five"]]}},
    {"name": "Test", "hours": {"mon": [["17:00", "09:00"]]}},
    {"name": "Test", "hours": {"mon": [["09:00", "17:00"]]}, "holidays": [{"date": "someday"}]},
])
def test_a_calendar_that_cannot_work_is_refused(client, as_, payload):
    assert client.post(f"{SLA}/calendars", json=payload, headers=as_("admin")).status_code == 400


@pytest.mark.database
def test_reordering_needs_every_policy_and_unknown_ones_are_404(client, as_):
    assert client.put(f"{SLA}/policies/order", json={"ids": ["11111111-1111-1111-1111-111111111111"]},
                      headers=as_("admin")).status_code == 400
    missing = "11111111-1111-1111-1111-111111111111"
    assert client.get(f"{SLA}/policies/{missing}", headers=as_("admin")).status_code == 404
    assert client.put(f"{SLA}/calendars/{missing}", json={}, headers=as_("admin")).status_code == 404
    assert client.get(f"{SLA}/tickets/{missing}", headers=as_("admin")).status_code == 404
