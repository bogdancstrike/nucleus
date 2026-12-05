"""The pipeline as a board: one column per stage, with totals."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from sqlalchemy import or_

from src.core.utils.value_cleaners import whole
from src.core.utils.clock import now
from src.services.records.contracts.fields import _base
from src.services.records.contracts.vocabulary import (
    DEFAULT_PROBABILITY,
    MANAGE,
    OPEN_STAGES,
    STAGE_LABELS,
    STAGES,
    VIEW,
)
from src.services.records.contracts.lifecycle import _catch_up
from src.services.records.contracts.serializers import _bands, _card
from src.services.records.contracts.pipeline import _filtered


def _summary(cards: list[dict[str, Any]]) -> dict[str, Any]:
    open_cards = [c for c in cards if c["stage"] in OPEN_STAGES]
    return {
        "open": len(open_cards),
        "pipeline": round(sum(c["value"] for c in open_cards), 2),
        "weighted": round(sum(c["weighted"] for c in open_cards), 2),
        "at_risk": sum(1 for c in open_cards if c["at_risk"]),
        "at_risk_value": round(sum(c["value"] for c in open_cards if c["at_risk"]), 2),
        "due_90": sum(1 for c in open_cards if c["days_to_end"] is not None and c["days_to_end"] <= 90),
    }


def board(session, args, *, principal) -> dict[str, Any]:
    """The pipeline: one column per stage, cards in rank order, totals per column."""
    from src.models.records_analytics import Contract

    principal.require(VIEW)
    _catch_up(session)
    statement = _filtered(_base(), args)
    # A closed column shows what closed recently, not every renewal ever won.
    days = whole("closed_days must be a whole number of days.", details={"field": "closed_days"})(
        args.get("closed_days") or 120
    )
    horizon = now() - timedelta(days=max(1, min(days, 3650)))
    statement = statement.where(or_(Contract.stage.in_(OPEN_STAGES), Contract.closed_at >= horizon,
                                    Contract.closed_at.is_(None)))
    rows = session.scalars(statement.order_by(Contract.rank, Contract.end_date)).unique().all()
    today = now().date()
    bands = _bands(session, {r.customer_id for r in rows})
    columns = []
    for stage in STAGES:
        cards = [_card(r, bands, today) for r in rows if r.stage == stage]
        columns.append({
            "stage": stage, "label": STAGE_LABELS[stage], "probability": DEFAULT_PROBABILITY[stage],
            "count": len(cards), "value": round(sum(c["value"] for c in cards), 2),
            "weighted": round(sum(c["weighted"] for c in cards), 2),
            "at_risk": sum(1 for c in cards if c["at_risk"]), "cards": cards,
        })
    every = [c for col in columns for c in col["cards"]]
    return {"columns": columns, "summary": _summary(every), "can_manage": principal.can(MANAGE)}


def _quarter(day: date) -> tuple[int, int]:
    return day.year, (day.month - 1) // 3 + 1
