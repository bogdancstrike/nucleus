"""The dimensions, measures, filters and totals an analysis selects."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.core.data.query import Field
from src.services.analytics.analysis.vocabulary import (
    _AGGREGATION_WORDS,
    AGGREGATIONS,
    DIMENSION_KINDS,
    GRANULARITIES,
    MEASURE_KINDS,
    Dimension,
    Measure,
)
from src.services.records.explorer import Resource


def _dimensions(resource: Resource, payload: dict[str, Any]) -> list[Dimension]:
    raw = payload.get("dimensions") or []
    if not isinstance(raw, (list, tuple)):
        raise ValidationError("dimensions must be an array of field names.")
    if len(raw) > 2:
        # Two is what a chart can draw — a series and a stack. A third is a
        # pivot table, which is a different screen and a different endpoint.
        raise ValidationError(
            "An analysis groups by at most two fields.", details={"dimensions": list(raw)},
        )

    out: list[Dimension] = []
    for entry in raw:
        name = entry.get("field") if isinstance(entry, dict) else entry
        granularity = str(entry.get("granularity") or "") if isinstance(entry, dict) else ""
        field = resource.fields.by_name.get(str(name or ""))
        if field is None or field.kind not in DIMENSION_KINDS:
            raise ValidationError(
                f"{name} cannot be grouped by.",
                details={
                    "field": str(name or ""),
                    "available": [
                        item.name for item in resource.fields.fields
                        if item.kind in DIMENSION_KINDS and item.filterable
                    ],
                },
            )
        if granularity and granularity not in GRANULARITIES:
            raise ValidationError(
                "Unknown granularity.",
                details={"granularity": granularity, "allowed": list(GRANULARITIES)},
            )
        if granularity and field.kind != "datetime":
            raise ValidationError(
                "Only a date can be bucketed.", details={"field": field.name},
            )
        # A date grouped without a bucket is one row per instant, which is not
        # an analysis. Default to the month, which is what people mean.
        if field.kind == "datetime" and not granularity:
            granularity = "month"
        out.append(Dimension(field, granularity))
    return out


def _measures(resource: Resource, payload: dict[str, Any]) -> list[Measure]:
    raw = payload.get("measures") or payload.get("metrics") or []
    if not isinstance(raw, (list, tuple)):
        raise ValidationError("measures must be an array.")
    if not raw:
        # Counting rows is the analysis nobody has to ask for.
        return [Measure("count", "Record count", "count", None)]
    if len(raw) > 4:
        raise ValidationError("An analysis computes at most four measures.")

    out: list[Measure] = []
    for entry in raw:
        if isinstance(entry, str):
            entry = {"aggregation": "count"} if entry == "count" else {"aggregation": "sum", "field": entry}
        if not isinstance(entry, dict):
            raise ValidationError("Each measure must be an object or a field name.")
        aggregation = str(entry.get("aggregation") or entry.get("kind") or "count").lower()
        if aggregation not in AGGREGATIONS:
            raise ValidationError(
                "Unknown aggregation.",
                details={"aggregation": aggregation, "allowed": sorted(AGGREGATIONS)},
            )
        if aggregation == "count":
            out.append(Measure("count", "Record count", "count", None))
            continue
        name = str(entry.get("field") or "")
        field = resource.fields.by_name.get(name)
        if field is None or field.kind not in MEASURE_KINDS:
            raise ValidationError(
                f"{name} cannot be measured.",
                details={
                    "field": name,
                    "available": [
                        item.name for item in resource.fields.fields
                        if item.kind in MEASURE_KINDS
                    ],
                },
            )
        out.append(Measure(f"{aggregation}:{name}", _measure_label(aggregation, field),
                           aggregation, field))
    return out


def _measure_label(aggregation: str, field: Field) -> str:
    """What the number is called, rather than which function produced it.

    A column already named "Total" does not become "total total": the word is
    prefixed only when the field does not already say it.
    """
    word = _AGGREGATION_WORDS[aggregation]
    title = field.title.lower()
    return title if title.startswith(word) else f"{word} {title}"
