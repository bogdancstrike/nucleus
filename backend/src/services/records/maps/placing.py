"""Folding records onto places: cities, coordinates and the metric shown."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.services.records.explorer import resource_for
from src.services.records.maps.mappables import Mappable, Metric


def _fold(points: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    """The same points added up one level higher — by country, or by region."""
    folded: dict[str, dict[str, Any]] = {}
    for point in points:
        bucket = folded.setdefault(
            str(point[key]), {"name": point[key], "rows": 0, "value": 0.0, "cities": 0}
        )
        bucket["rows"] += point["rows"]
        bucket["value"] += point["value"]
        bucket["cities"] += 1
    return sorted(folded.values(), key=lambda item: -item["value"] or -item["rows"])


def _metric(entry: Mappable, requested: Any) -> Metric:
    name = str(requested or "").strip() or entry.metrics[0][0]
    for metric in entry.metrics:
        if metric[0] == name:
            return metric
    raise ValidationError(
        "That dataset cannot be measured that way.",
        details={"metric": name, "allowed": [metric[0] for metric in entry.metrics]},
    )


def _placed(entry: Mappable, resource, statement):
    """The statement that can see a place, and the column holding it.

    An outer join, not an inner one: an order whose customer has been removed
    is still an order, and dropping it here would make the map's total quietly
    smaller than the list's. It lands in `unplaced` instead, which is where a
    row nobody can place belongs.
    """
    if entry.city_column:
        return statement, getattr(resource.model, entry.city_column)

    hop, related_key, column = entry.via or ("", "", "")
    related = resource_for(related_key).model
    joined = statement.join(
        related, getattr(resource.model, hop) == related.id, isouter=True
    )
    return joined, getattr(related, column)


def _city_of(value: Any) -> str:
    """The city out of whatever the column holds.

    A device's location is "Berlin — Depot 4"; a customer's city is "Berlin".
    Splitting on the separator the seed writes keeps one gazetteer serving both
    rather than a second lookup keyed on site strings.
    """
    text = str(value or "").strip()
    return text.split("—")[0].strip() if "—" in text else text
