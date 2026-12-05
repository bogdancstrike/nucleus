"""The sweep: escalating tickets near or past their targets."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select

from src.core import audit, vocabulary
from src.core.utils.clock import now
from src.core.utils.pagination import parse_uuid
from src.models.decisions.sla import SlaPolicy, TicketSla
from src.services.decisions.sla.business_hours import CLOSED, MANAGE, business_minutes_between


def sweep(session, *, principal) -> dict[str, int]:
    """Fire every escalation step that is due, across open tickets."""
    principal.require(MANAGE)
    from src.models.business import Ticket

    moment = now()
    fired = 0
    rows = session.execute(
        select(Ticket, TicketSla).join(TicketSla, TicketSla.ticket_id == Ticket.id)
        .where(Ticket.deleted_at.is_(None), Ticket.status.notin_(CLOSED), TicketSla.policy_id.is_not(None))
    ).unique().all()
    for ticket, state in rows:
        if state.policy is not None:
            fired += len(_escalate(session, ticket, state, state.policy, moment))
    return {"checked": len(rows), "fired": fired}


def _target(policy: SlaPolicy | None, priority: str) -> dict[str, int]:
    if policy is None:
        return {}
    raw = (policy.targets or {}).get(priority) or {}
    return {key: int(raw[key]) for key in ("first_response", "resolution") if raw.get(key)}


def clock_start(ticket, policy: SlaPolicy | None, moment: datetime | None = None) -> datetime:
    """When the clock started: the ticket's arrival, or the policy's, if later.

    A policy is a promise made from the day it exists. Measuring a ticket
    raised a quarter ago against a target written this morning would report
    every old ticket as breached on the day the policy was introduced, which
    is a statement about the policy rather than about the service.
    """
    created = ticket.created_at or moment or now()
    since = getattr(policy, "created_at", None) if policy is not None else None
    return max(created, since) if since else created


def _percent(state: TicketSla, policy: SlaPolicy, ticket, moment: datetime) -> float | None:
    target = _target(policy, ticket.priority).get("resolution")
    if not target:
        return None
    spent = business_minutes_between(policy.calendar, clock_start(ticket, policy, moment), moment) - (state.paused_minutes or 0)
    if state.paused_since is not None:
        spent -= business_minutes_between(policy.calendar, state.paused_since, moment)
    return max(0.0, spent * 100.0 / target)


def _escalate(session, ticket, state: TicketSla, policy: SlaPolicy, moment: datetime) -> list[int]:
    from src.models.identity import User
    from src.services.collaboration import notifications

    percent = _percent(state, policy, ticket, moment)
    if percent is None:
        return []
    fired = set(state.escalations_fired or [])
    newly = []
    for index, step in enumerate(policy.escalations or []):
        if index in fired or percent < float(step.get("at_percent") or 0):
            continue
        action = step.get("action")
        target_user = None
        if step.get("target") == "assignee":
            target_user = ticket.assignee_id
        elif step.get("target") == "manager" and ticket.assignee_id:
            assignee = session.get(User, ticket.assignee_id)
            target_user = assignee.manager_id if assignee else None
        elif step.get("user_id"):
            target_user = parse_uuid(step.get("user_id"), field="user_id")
        if action == "NOTIFY" and target_user:
            notifications.publish(
                session, user_id=target_user,
                title=f"{ticket.reference} is at {int(step.get('at_percent'))}% of its SLA",
                category="ALERT", severity="CRITICAL" if percent >= 100 else "WARNING",
                body=f"{policy.name}: {ticket.subject}", link=f"/tickets/{ticket.id}",
                icon="alert-triangle", resource_type="ticket", resource_id=str(ticket.id),
                group_key=f"sla:{ticket.id}",
            )
        elif action == "ASSIGN" and target_user:
            ticket.assignee_id = target_user
        elif action == "RAISE_PRIORITY":
            order = list(vocabulary.PRIORITY)
            if ticket.priority in order and order.index(ticket.priority) < len(order) - 1:
                ticket.priority = order[order.index(ticket.priority) + 1]
        newly.append(index)
        audit.record(session, action="ESCALATE", resource_type="ticket", resource_id=ticket.id,
                     resource_label=ticket.reference, principal=None,
                     after={"step": index, "action": action, "percent": round(percent)},
                     message=f"SLA escalation: {action.lower().replace('_', ' ')} at {round(percent)}%",
                     activity=False)
    if newly:
        state.escalations_fired = sorted(fired | set(newly))
        session.flush()
    return newly
