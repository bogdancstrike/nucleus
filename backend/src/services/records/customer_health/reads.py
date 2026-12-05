"""One customer's health, and the portfolio."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import found_or_404
from src.services.records.customer_health.recompute_job import recompute
from src.services.records.customer_health.scoring_model import (
    BAND_LABELS,
    DEFAULT_THRESHOLDS,
    SIGNALS,
    VIEW,
    _merged,
    active_model,
)


def customer(session, customer_id: Any, *, principal, days: int = 90) -> dict[str, Any]:
    """One customer's score, band, breakdown and trend."""
    from src.models.business import Customer
    from src.models.records_analytics import CustomerHealth, CustomerHealthSnapshot

    principal.require(VIEW)
    identifier = parse_uuid(customer_id, field="customer_id")
    row = found_or_404(
        session.scalars(select(Customer).where(Customer.id == identifier, Customer.deleted_at.is_(None))).first(),
        "That customer does not exist.",
        details={"id": str(customer_id)},
    )
    health = session.scalars(select(CustomerHealth).where(CustomerHealth.customer_id == identifier)).first()
    if health is None:
        recompute(session, notify=False, customer_ids=[identifier])
        health = session.scalars(select(CustomerHealth).where(CustomerHealth.customer_id == identifier)).first()
    span = max(7, min(365, int(days)))
    trend = session.execute(
        select(CustomerHealthSnapshot.day, CustomerHealthSnapshot.score, CustomerHealthSnapshot.band,
               CustomerHealthSnapshot.components)
        .where(CustomerHealthSnapshot.customer_id == identifier,
               CustomerHealthSnapshot.day >= now().date() - timedelta(days=span))
        .order_by(CustomerHealthSnapshot.day)
    ).all()
    model = active_model(session)
    return {
        "customer": {"id": str(row.id), "name": row.name, "code": row.code},
        **_health_dict(health),
        "trend": [
            {"day": day.isoformat(), "score": value, "band": band, "components": components or {}}
            for day, value, band, components in trend
        ],
        "thresholds": _merged(DEFAULT_THRESHOLDS, model.thresholds or {})["bands"],
    }


def _health_dict(health) -> dict[str, Any]:
    components = health.components or {}
    return {
        "score": health.score,
        "band": health.band,
        "band_label": BAND_LABELS.get(health.band, health.band),
        "previous_band": health.previous_band,
        "band_changed_at": health.band_changed_at.isoformat() if health.band_changed_at else None,
        "delta_7d": health.delta_7d,
        "delta_30d": health.delta_30d,
        "computed_at": health.computed_at.isoformat() if health.computed_at else None,
        "components": [components[key] for key in SIGNALS if key in components],
    }
