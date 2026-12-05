"""Telling account owners about customers whose health dropped."""

from __future__ import annotations

from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import and_, func, select

from src.services.records.customer_health.scoring import score
from src.services.records.customer_health.scoring_model import BAND_LABELS, CONFIGURE


def _scores_on(session, ids: list[UUID], days: tuple[date, ...]) -> dict[UUID, dict[int, int]]:
    """Each customer's snapshot score on each of `days` (by index), or the nearest before."""
    from src.models.records_analytics import CustomerHealthSnapshot

    out: dict[UUID, dict[int, int]] = {}
    for index, day in enumerate(days):
        latest = (
            select(CustomerHealthSnapshot.customer_id, func.max(CustomerHealthSnapshot.day).label("day"))
            .where(CustomerHealthSnapshot.customer_id.in_(ids), CustomerHealthSnapshot.day <= day,
                   CustomerHealthSnapshot.day >= day - timedelta(days=7))
            .group_by(CustomerHealthSnapshot.customer_id)
            .subquery()
        )
        rows = session.execute(
            select(CustomerHealthSnapshot.customer_id, CustomerHealthSnapshot.score)
            .join(latest, and_(latest.c.customer_id == CustomerHealthSnapshot.customer_id,
                               latest.c.day == CustomerHealthSnapshot.day))
        )
        for customer_id, value in rows:
            out.setdefault(customer_id, {})[index] = int(value)
    return out


def _alert_drops(session, dropped: list[tuple[UUID, str, str, int]]) -> int:
    """An in-app notification per customer that moved to a worse band."""
    from src.models.business import Customer
    from src.models.identity import Role, User
    from src.services.collaboration import notifications

    customers = {
        row.id: row for row in session.scalars(select(Customer).where(Customer.id.in_([d[0] for d in dropped])))
    }
    configurers: list[UUID] | None = None
    sent = 0
    for customer_id, before, after, value in dropped:
        customer = customers.get(customer_id)
        if customer is None:  # pragma: no cover - deleted between gather and alert
            continue
        recipients = [customer.account_manager_id] if customer.account_manager_id else None
        if not recipients:
            if configurers is None:
                roles = [r.code for r in session.scalars(select(Role)) if CONFIGURE in (r.permissions or [])]
                configurers = list(session.scalars(
                    select(User.id).join(Role, Role.id == User.role_id).where(Role.code.in_(roles), User.deleted_at.is_(None))
                ).all()) if roles else []
            recipients = configurers
        for user_id in recipients:
            notifications.publish(
                session, user_id=user_id, category="ALERT",
                severity="CRITICAL" if after == "CRITICAL" else "WARNING",
                title=f"{customer.name} dropped to {BAND_LABELS[after].lower()}",
                body=f"Health score {value} — was {BAND_LABELS[before].lower()}.",
                link=f"/customers/{customer_id}?tab=health",
                icon="heart", resource_type="customer", resource_id=str(customer_id),
                group_key=f"health:{customer_id}",
                metadata={"from": before, "to": after, "score": value},
            )
            sent += 1
    return sent
