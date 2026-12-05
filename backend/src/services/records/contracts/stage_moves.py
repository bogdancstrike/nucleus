"""Moving a contract on the pipeline board: stage, rank and the lost-race guard."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.records.contracts.fields import _base, _load, _value
from src.services.records.contracts.vocabulary import MANAGE, STAGES
from src.services.records.contracts.serializers import _detail
from src.services.records.contracts.changes import _refuse_lost_race, apply
from src.core.utils.cleaners import string_of


def move(session, contract_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """A drag on the board: a stage, and a place among the cards there."""
    from src.models.records_analytics import Contract

    principal.require(MANAGE)
    if not isinstance(payload, dict):
        raise ValidationError("The move must be a JSON object.")
    row = _load(session, contract_id)
    _refuse_lost_race(row, payload.get("expected_updated_at"))
    stage = (string_of(payload.get("stage"), field="stage") or row.stage).upper()
    if stage not in STAGES:
        raise ValidationError("Unknown stage.", details={"stage": stage, "allowed": list(STAGES)})
    neighbours = session.scalars(
        _base().where(Contract.stage == stage, Contract.id != row.id).order_by(Contract.rank)
    ).all()
    before_id = string_of(payload.get("before_id"), field="before_id")
    index = next((i for i, n in enumerate(neighbours) if str(n.id) == before_id), len(neighbours))
    previous = neighbours[index - 1].rank if index > 0 else None
    following = neighbours[index].rank if index < len(neighbours) else None
    if previous is None and following is None:
        rank = 1024.0
    elif previous is None:
        rank = following - 1024.0
    elif following is None:
        rank = previous + 1024.0
    else:
        rank = (previous + following) / 2
    row.rank = rank
    values: dict[str, Any] = {"stage": stage}
    if payload.get("probability") not in (None, ""):
        values["probability"] = _value(session, "probability", "percent", payload.get("probability"))
    if stage == "CHURNED" and payload.get("churn_reason"):
        values["churn_reason"] = _value(session, "churn_reason", "text", payload.get("churn_reason"))
    changed = apply(session, row, values, principal=principal)
    if not changed:
        row.updated_at = now()
        session.flush()
    return _detail(session, row, principal)
