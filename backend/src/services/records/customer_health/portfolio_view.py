"""The portfolio view: every customer's health at once, banded and sorted."""

from __future__ import annotations

from typing import Any

from sqlalchemy import case, func, or_, select

from src.core.http.errors import ValidationError
from src.services.records.customer_health.scoring_model import (
    BAND_LABELS,
    BANDS,
    CONFIGURE,
    DEFAULT_THRESHOLDS,
    VIEW,
    _merged,
    active_model,
)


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
