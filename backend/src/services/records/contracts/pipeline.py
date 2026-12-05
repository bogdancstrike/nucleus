"""The contract list, its summary, and the board."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from sqlalchemy import and_, func, or_, select

from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.records.contracts.fields import _base
from src.services.records.contracts.vocabulary import (
    AT_RISK_BANDS,
    MANAGE,
    OPEN_STAGES,
    STAGE_LABELS,
    STAGES,
    VIEW,
)
from src.services.records.contracts.serializers import _bands, _card


def _filtered(statement, args):
    from src.models.business import Customer
    from src.models.records_analytics import Contract

    stages = [s.strip().upper() for s in str(args.get("stage") or "").split(",") if s.strip()]
    if stages:
        bad = [s for s in stages if s not in STAGES]
        if bad:
            raise ValidationError("Unknown stage.", details={"stage": bad, "allowed": list(STAGES)})
        statement = statement.where(Contract.stage.in_(stages))
    if args.get("owner_id"):
        statement = statement.where(Contract.owner_id == parse_uuid(args.get("owner_id"), field="owner_id"))
    if args.get("customer_id"):
        statement = statement.where(Contract.customer_id == parse_uuid(args.get("customer_id"), field="customer_id"))
    term = str(args.get("q") or "").strip()
    if term:
        statement = statement.join(Customer, Customer.id == Contract.customer_id).where(or_(
            Contract.title.ilike(f"%{term}%"), Contract.reference.ilike(f"%{term}%"), Customer.name.ilike(f"%{term}%"),
        ))
    for key, op in (("ending_from", "ge"), ("ending_to", "le")):
        if args.get(key):
            try:
                day = date.fromisoformat(str(args.get(key))[:10])
            except ValueError as exc:
                raise ValidationError(f"{key} must be a date.", details={"field": key}) from exc
            statement = statement.where(Contract.end_date >= day if op == "ge" else Contract.end_date <= day)
    return statement


def listing(session, args, *, principal) -> dict[str, Any]:
    """One page of contracts, with the summary of every match.

    Filtered, summed, sorted and paged by the database: the whole table used
    to be loaded and turned into cards to show fifty of them.
    """
    from src.models.records_analytics import Contract, CustomerHealth as Health

    principal.require(VIEW)
    try:
        page = max(1, int(args.get("page") or 1))
        size = max(1, min(200, int(args.get("page_size") or 50)))
    except (TypeError, ValueError) as exc:
        raise ValidationError("page and page_size must be integers.") from exc
    statement = _filtered(_base(), args).outerjoin(Health, Health.customer_id == Contract.customer_id)
    open_now = Contract.stage.in_(OPEN_STAGES)
    at_risk = and_(open_now, Health.band.in_(AT_RISK_BANDS))
    if str(args.get("at_risk") or "").lower() in ("1", "true", "yes"):
        statement = statement.where(at_risk)
    weighted = func.round(Contract.value * Contract.probability / 100, 2)
    today = now().date()

    matched = statement.with_only_columns(
        Contract.id, Contract.stage, Contract.value, Contract.end_date,
        weighted.label("weighted"), at_risk.label("at_risk"),
    ).order_by(None).subquery()
    opened = matched.c.stage.in_(OPEN_STAGES)
    total, count_open, pipeline_value, weighted_value, risky, risky_value, due = session.execute(select(
        func.count(),
        func.count().filter(opened),
        func.coalesce(func.sum(matched.c.value).filter(opened), 0),
        func.coalesce(func.sum(matched.c.weighted).filter(opened), 0),
        func.count().filter(opened, matched.c.at_risk),
        func.coalesce(func.sum(matched.c.value).filter(opened, matched.c.at_risk), 0),
        func.count().filter(opened, matched.c.end_date <= today + timedelta(days=90)),
    )).one()

    sort = str(args.get("sort") or "end_date")
    keys = {"value": Contract.value, "probability": Contract.probability, "weighted": weighted}
    order = [Contract.end_date, Contract.reference]
    if sort in keys:
        descending = str(args.get("order") or "desc") == "desc"
        order = [keys[sort].desc() if descending else keys[sort].asc(), *order]
    rows = session.scalars(statement.order_by(*order, Contract.id)
                           .offset((page - 1) * size).limit(size)).unique().all()
    bands = _bands(session, {r.customer_id for r in rows})
    return {
        "items": [_card(r, bands, today) for r in rows],
        "total": int(total),
        "page": page,
        "page_size": size,
        "summary": {
            "open": int(count_open),
            "pipeline": round(float(pipeline_value), 2),
            "weighted": round(float(weighted_value), 2),
            "at_risk": int(risky),
            "at_risk_value": round(float(risky_value), 2),
            "due_90": int(due),
        },
        "stages": [{"key": s, "label": STAGE_LABELS[s]} for s in STAGES],
        "can_manage": principal.can(MANAGE),
    }
