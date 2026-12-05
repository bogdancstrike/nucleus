"""Which policy a ticket falls under, and its SLA clock."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select

from src.core.utils.clock import now
from src.models.decisions.sla import SlaPolicy, TicketSla
from src.services.decisions.sla.business_hours import (
    CLOSED,
    add_business_minutes,
    business_minutes_between,
)
from src.services.decisions.sla.escalation import _escalate, _target, clock_start


def _policies(session) -> list[SlaPolicy]:
    return list(session.scalars(
        select(SlaPolicy).where(SlaPolicy.deleted_at.is_(None))
        .order_by(SlaPolicy.position, SlaPolicy.created_at)
    ).unique())


def matches(policy: SlaPolicy, ticket, customer) -> bool:
    conditions = policy.conditions or {}
    if conditions.get("customer_ids") and str(ticket.customer_id) not in {
        str(item) for item in conditions["customer_ids"]
    }:
        return False
    if conditions.get("segments") and (customer is None or customer.segment not in conditions["segments"]):
        return False
    if conditions.get("categories") and ticket.category not in conditions["categories"]:
        return False
    if conditions.get("channels") and ticket.channel not in conditions["channels"]:
        return False
    return True


def policy_for(session, ticket, *, policies: list[SlaPolicy] | None = None) -> SlaPolicy | None:
    customer = ticket.customer if ticket.customer_id else None
    for policy in policies if policies is not None else _policies(session):
        if policy.active and matches(policy, ticket, customer):
            return policy
    return None


def _state(session, ticket) -> TicketSla:
    state = session.scalars(select(TicketSla).where(TicketSla.ticket_id == ticket.id)).first()
    if state is None:
        state = TicketSla(ticket_id=ticket.id, paused_minutes=0, escalations_fired=[])
        session.add(state)
    return state


def compute(session, ticket, *, moment: datetime | None = None, policies=None, sweep: bool = True) -> TicketSla:
    """Recompute one ticket's clock, and write its deadline and breach flag."""
    moment = moment or now()
    state = _state(session, ticket)
    policy = policy_for(session, ticket, policies=policies)
    if state.policy_id != (policy.id if policy else None):
        state.escalations_fired = []
    state.policy_id = policy.id if policy else None
    state.policy = policy
    calendar = policy.calendar if policy else None

    paused_statuses = set((policy.pause_statuses if policy else None) or [])
    if ticket.status in paused_statuses and ticket.status not in CLOSED:
        if state.paused_since is None:
            state.paused_since = moment
    elif state.paused_since is not None:
        state.paused_minutes = (state.paused_minutes or 0) + max(
            0, business_minutes_between(calendar, state.paused_since, moment))
        state.paused_since = None

    target = _target(policy, ticket.priority)
    created = clock_start(ticket, policy, moment)
    state.first_response_due_at = (
        add_business_minutes(calendar, created, target["first_response"])
        if "first_response" in target else None
    )
    if "resolution" in target:
        state.resolution_due_at = add_business_minutes(
            calendar, created, target["resolution"] + (state.paused_minutes or 0))
    else:
        state.resolution_due_at = None
    state.computed_at = moment

    if policy is not None:
        ticket.due_at = state.resolution_due_at
        finished = ticket.resolved_at if ticket.status in CLOSED and ticket.resolved_at else None
        if state.resolution_due_at is None:
            ticket.sla_breached = False
        elif state.paused_since is not None:
            ticket.sla_breached = state.paused_since > state.resolution_due_at
        else:
            ticket.sla_breached = (finished or moment) > state.resolution_due_at
    session.flush()
    if sweep and policy is not None and ticket.status not in CLOSED:
        _escalate(session, ticket, state, policy, moment)
    return state
