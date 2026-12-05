"""Recomputing scores (the daily job) and alerting on band drops."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import select

from src.core.utils.clock import now
from src.services.analytics import jobs as analytics_jobs
from src.services.records.customer_health.inputs import gather
from src.services.records.customer_health.scoring import score
from src.services.records.customer_health.scoring_model import (
    BANDS,
    CONFIGURE,
    SIGNALS,
    active_model,
)
from src.services.records.customer_health.drop_alerts import _alert_drops, _scores_on


@analytics_jobs.runner("analytics.customer-health")
def _daily_job(session) -> tuple[dict[str, Any], str, int]:
    outcome = recompute(session, notify=True)
    line = (f"{outcome['customers']} customer(s) scored, {outcome['dropped']} dropped a band, "
            f"{outcome['improved']} improved")
    return outcome, line, outcome["customers"]


def recompute(session, *, principal=None, notify: bool = True, customer_ids: list[UUID] | None = None,
              today: datetime | None = None) -> dict[str, Any]:
    """Score every customer (or the ones named), snapshot today, report changes."""
    from src.models.records_analytics import CustomerHealth, CustomerHealthSnapshot

    if principal is not None:
        principal.require(CONFIGURE)
    moment = today or now()
    model = active_model(session)
    inputs = gather(session, today=moment, thresholds=model.thresholds or {}, customer_ids=customer_ids)
    if not inputs:
        return {"customers": 0, "dropped": 0, "improved": 0, "computed_at": moment.isoformat()}

    current = {
        row.customer_id: row
        for row in session.scalars(select(CustomerHealth).where(CustomerHealth.customer_id.in_(list(inputs))))
    }
    day = moment.date()
    snapshots = {
        row.customer_id: row
        for row in session.scalars(
            select(CustomerHealthSnapshot).where(
                CustomerHealthSnapshot.customer_id.in_(list(inputs)), CustomerHealthSnapshot.day == day,
            )
        )
    }
    history = _scores_on(session, list(inputs), (day - timedelta(days=7), day - timedelta(days=30)))

    dropped: list[tuple[UUID, str, str, int]] = []
    improved = 0
    for customer_id, values in inputs.items():
        result = score(values, model.weights, model.thresholds or {}, today=moment)
        row = current.get(customer_id)
        if row is None:
            row = CustomerHealth(customer_id=customer_id, score=result["score"], band=result["band"])
            session.add(row)
        else:
            if row.band != result["band"]:
                if BANDS.index(result["band"]) > BANDS.index(row.band):
                    dropped.append((customer_id, row.band, result["band"], result["score"]))
                else:
                    improved += 1
                row.previous_band = row.band
                row.band_changed_at = moment
        row.score = result["score"]
        row.band = result["band"]
        row.components = result["components"]
        row.computed_at = moment
        week, month = history.get(customer_id, {}).get(0), history.get(customer_id, {}).get(1)
        row.delta_7d = None if week is None else result["score"] - week
        row.delta_30d = None if month is None else result["score"] - month

        compact = {key: result["components"][key]["score"] for key in SIGNALS}
        snapshot = snapshots.get(customer_id)
        if snapshot is None:
            session.add(CustomerHealthSnapshot(
                customer_id=customer_id, day=day, score=result["score"], band=result["band"], components=compact,
            ))
        else:
            snapshot.score, snapshot.band, snapshot.components = result["score"], result["band"], compact
    session.flush()

    if notify and dropped:
        _alert_drops(session, dropped)
    return {
        "customers": len(inputs),
        "dropped": len(dropped),
        "improved": improved,
        "computed_at": moment.isoformat(),
    }
