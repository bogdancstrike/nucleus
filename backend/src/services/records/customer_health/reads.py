"""One customer's health, and the portfolio."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import case, func, or_, select

from src.core.clock import now
from src.core.errors import ValidationError
from src.core.pagination import parse_uuid
from src.core.repository import found_or_404
from src.services.records.customer_health.recompute_job import recompute
from src.services.records.customer_health.scoring_model import (
    BAND_LABELS,
    BANDS,
    CONFIGURE,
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


def portfolio(session, args, *, principal) -> dict[str, Any]:
    """The book by health: distribution, histogram, movers, and a filtered list.

    Counted, ranked and paged by the database: the whole book used to be
    loaded into Python on every visit to filter it and show 25 rows.
    """
    from src.models.business import Customer
    from src.models.records_analytics import CustomerHealth as Health

    principal.require(VIEW)
    try:
        page = max(1, int(args.get("page") or 1))
        size = max(1, min(100, int(args.get("page_size") or 25)))
    except (TypeError, ValueError) as exc:
        raise ValidationError("page and page_size must be integers.") from exc
    period = "delta_7d" if str(args.get("period") or "30d") == "7d" else "delta_30d"
    moved_by = getattr(Health, period)

    def book(*columns):
        return (select(*columns).select_from(Health).join(Customer, Customer.id == Health.customer_id)
                .where(Customer.deleted_at.is_(None)))

    count, total, computed = session.execute(
        book(func.count(), func.coalesce(func.sum(Health.score), 0), func.max(Health.computed_at))
    ).one()
    distribution = {band: 0 for band in BANDS}
    distribution.update(dict(session.execute(book(Health.band, func.count()).group_by(Health.band)).all()))
    bucket = func.least(9, func.greatest(0, Health.score // 10))
    histogram = [0] * 10
    for index, n in session.execute(book(bucket, func.count()).group_by(bucket)).all():
        histogram[int(index)] += n

    def entry(health, cust) -> dict[str, Any]:
        return {
            "id": str(cust.id), "name": cust.name, "code": cust.code, "segment": cust.segment,
            "score": health.score, "band": health.band, "previous_band": health.previous_band,
            "delta_7d": health.delta_7d, "delta_30d": health.delta_30d,
            "lifetime_value": float(cust.lifetime_value or 0),
            "band_changed_at": health.band_changed_at.isoformat() if health.band_changed_at else None,
        }

    def pairs(statement) -> list[dict[str, Any]]:
        return [entry(h, c) for h, c in session.execute(statement).all()]

    up = pairs(book(Health, Customer).where(moved_by > 0).order_by(moved_by.desc(), Customer.id).limit(5))
    down = pairs(book(Health, Customer).where(moved_by < 0).order_by(moved_by.asc(), Customer.id).limit(5))
    rank = {band: index for index, band in enumerate(BANDS)}
    drops = pairs(
        book(Health, Customer)
        .where(Health.band_changed_at.is_not(None), Health.previous_band.is_not(None),
               case(rank, value=Health.band, else_=-1) > case(rank, value=Health.previous_band, else_=99))
        .order_by(Health.band_changed_at.desc(), Customer.id).limit(6)
    )

    listed = book(Health, Customer)
    band = str(args.get("band") or "").upper()
    if band:
        listed = listed.where(Health.band == band)
    query = str(args.get("q") or "").strip()
    if query:
        listed = listed.where(or_(Customer.name.icontains(query, autoescape=True),
                                  Customer.code.icontains(query, autoescape=True)))
    matching = session.scalar(select(func.count()).select_from(listed.subquery())) or 0
    keys = {
        "score": Health.score,
        "delta": func.coalesce(moved_by, 0),
        "name": func.lower(Customer.name),
        "value": func.coalesce(Customer.lifetime_value, 0),
    }
    key = keys.get(str(args.get("sort") or "score"), keys["score"])
    descending = str(args.get("order") or "asc") == "desc"
    items = pairs(listed.order_by(key.desc() if descending else key.asc(), Customer.id)
                  .offset((page - 1) * size).limit(size))
    model = active_model(session)
    return {
        "total": count,
        "average": round(total / count) if count else None,
        "distribution": [{"band": key, "label": BAND_LABELS[key], "count": distribution.get(key, 0)} for key in BANDS],
        "histogram": [{"from": i * 10, "to": i * 10 + 9 if i < 9 else 100, "count": n} for i, n in enumerate(histogram)],
        "movers": {"period": "7d" if period == "delta_7d" else "30d", "up": up, "down": down},
        "drops": drops,
        "items": items,
        "matching": matching,
        "page": page,
        "page_size": size,
        "computed_at": computed.isoformat() if computed else None,
        "thresholds": _merged(DEFAULT_THRESHOLDS, model.thresholds or {})["bands"],
        "can_configure": principal.can(CONFIGURE),
    }
