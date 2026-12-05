"""One customer's score from its inputs."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from src.services.records.customer_health.scoring_model import (
    DEFAULT_THRESHOLDS,
    SIGNAL_LABELS,
    SIGNALS,
    _merged,
)
from src.services.records.customer_health.signal_scores import SIGNAL_SCORERS
from src.services.records.customer_health.signals import Inputs, _clamp, band_for


def score(inputs: Inputs, weights: dict[str, Any], thresholds: dict[str, Any], *, today: datetime) -> dict[str, Any]:
    """The score, its band and the breakdown, from one customer's inputs."""
    t = _merged(DEFAULT_THRESHOLDS, thresholds)
    parts = {key: scorer(inputs, t, today) for key, scorer in SIGNAL_SCORERS.items()}

    total_weight = sum(max(0, int(weights.get(key, 0))) for key in SIGNALS) or 1
    overall = 0.0
    for key in SIGNALS:
        weight = max(0, int(weights.get(key, 0)))
        contribution = parts[key]["score"] * weight / total_weight
        parts[key].update({
            "key": key,
            "label": SIGNAL_LABELS[key],
            "weight": weight,
            "share": round(weight * 100 / total_weight, 1),
            "contribution": round(contribution, 1),
        })
        overall += contribution
    final = int(round(_clamp(overall)))
    return {"score": final, "band": band_for(final, t), "components": parts}
