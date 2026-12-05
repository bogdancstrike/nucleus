"""Creating, changing and moving contracts."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ConflictError, ValidationError
from src.core.utils.naming import identifier, sequence_of
from src.services.records.contracts.fields import _ATTEMPTS, FIELDS, _check_dates, _load, coerce
from src.services.records.contracts.vocabulary import (
    CLOSED_STAGES,
    DEFAULT_PROBABILITY,
    MANAGE,
    STAGE_LABELS,
)
from src.services.records.contracts.lifecycle import _rescore
from src.services.records.contracts.serializers import _detail, state


def _next_reference(session) -> str:
    from src.models.records_analytics import Contract

    highest = session.scalar(select(func.max(Contract.reference)).where(Contract.reference.like("CTR-%")))
    return identifier("CTR", sequence_of(highest, prefix="CTR") + 1, width=5)


def create(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    from src.models.records_analytics import Contract

    principal.require(MANAGE)
    values = coerce(session, payload, creating=True)
    stage = values.get("stage") or "UPCOMING"
    values.setdefault("stage", stage)
    values.setdefault("probability", DEFAULT_PROBABILITY[stage])
    values.setdefault("owner_id", principal.user_id)
    values.setdefault("currency", "EUR")
    values.setdefault("billing", "ANNUAL")
    values.setdefault("notice_days", 60)
    values.setdefault("auto_renew", False)
    if "term_months" not in values:
        span = (values["end_date"] - values["start_date"]).days
        values["term_months"] = max(1, round(span / 30.44))
    for attempt in range(_ATTEMPTS):
        nested = session.begin_nested()
        row = Contract(reference=_next_reference(session), rank=_rank_at_end(session, stage),
                       stage_changed_at=now(), **values)
        if stage in CLOSED_STAGES:
            row.closed_at = now()
        _check_dates(row)
        session.add(row)
        try:
            session.flush()
        except IntegrityError as exc:
            nested.rollback()
            if attempt == _ATTEMPTS - 1:
                raise ConflictError("Could not allocate a contract reference. Try again.") from exc
            continue
        nested.commit()
        break
    audit.record(session, action="CREATE", resource_type="contract", resource_id=row.id,
                 resource_label=row.reference, principal=principal, after=state(row),
                 message=f"created contract {row.reference} — {row.title}")
    _rescore(session, row.customer_id)
    return _detail(session, row, principal)


def _rank_at_end(session, stage: str) -> float:
    from src.models.records_analytics import Contract

    highest = session.scalar(select(func.max(Contract.rank)).where(Contract.stage == stage, Contract.deleted_at.is_(None)))
    return float(highest or 0) + 1024.0


def _refuse_lost_race(row, expected: Any) -> None:
    if not expected:
        return
    try:
        seen = datetime.fromisoformat(str(expected).replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValidationError("expected_updated_at must be a timestamp.") from exc
    if seen.tzinfo is None:
        from datetime import timezone

        seen = seen.replace(tzinfo=timezone.utc)
    if abs((row.updated_at - seen).total_seconds()) > 1:
        raise ConflictError("Somebody else changed this contract while you were editing it.",
                            details={"id": str(row.id), "current": row.updated_at.isoformat()})


def apply(session, row, values: dict[str, Any], *, principal, action: str | None = None,
          message: str | None = None, metadata: dict[str, Any] | None = None) -> set[str]:
    """Set coerced values on a contract and audit what moved. Shared with restore."""
    before_all = state(row)
    previous_customer = row.customer_id
    if "stage" in values and values["stage"] != row.stage:
        row.stage_changed_at = now()
        row.closed_at = now() if values["stage"] in CLOSED_STAGES else None
        if "probability" not in values:
            values = {**values, "probability": DEFAULT_PROBABILITY[values["stage"]]}
    for name, value in values.items():
        setattr(row, name, value)
    _check_dates(row)
    after_all = state(row)
    changed = {name for name in values if before_all.get(name) != after_all.get(name)}
    if not changed:
        return changed
    row.updated_at = now()
    session.flush()
    audit.record(
        session,
        action=action or ("STATUS_CHANGE" if changed <= {"stage", "probability"} and "stage" in changed else "UPDATE"),
        resource_type="contract", resource_id=row.id, resource_label=row.reference, principal=principal,
        before={k: before_all[k] for k in changed}, after={k: after_all[k] for k in changed},
        message=message or (f"moved {row.reference} to {STAGE_LABELS[row.stage].lower()}"
                            if "stage" in changed else f"updated {row.reference} ({', '.join(sorted(changed))})"),
        metadata=metadata,
    )
    _rescore(session, row.customer_id)
    if previous_customer != row.customer_id:
        _rescore(session, previous_customer)
    return changed


def update(session, contract_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(MANAGE)
    row = _load(session, contract_id)
    _refuse_lost_race(row, (payload or {}).get("expected_updated_at") if isinstance(payload, dict) else None)
    values = coerce(session, payload, creating=False)
    if not values:
        raise ValidationError("Nothing to write.", details={"editable": sorted(FIELDS)})
    apply(session, row, values, principal=principal)
    return _detail(session, row, principal)
