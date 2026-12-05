"""The analysis catalogue a chart builder reads: datasets, their measures, dimensions and periods."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import resolve_range
from src.services.records.explorer import Resource
from src.services.analytics.analysis.vocabulary import (
    AGGREGATIONS,
    CALENDAR_PERIODS,
    DIMENSION_KINDS,
    GRANULARITIES,
    MEASURE_KINDS,
    PERIODS,
)


def catalogue(*, principal) -> dict[str, Any]:
    """What can be grouped, what can be measured, and over which periods.

    Derived from the same `Resource` declarations the explorer publishes, so a
    field that appears in the query builder appears here the same day — and one
    that is removed disappears from both.
    """
    from src.services.records.explorer import resources

    datasets = []
    for resource in resources().values():
        if not principal.can(resource.permission):
            continue
        datasets.append({
            "key": resource.key,
            "label": resource.label,
            "description": resource.description,
            "path": resource.path,
            "dimensions": [
                {"name": field.name, "label": field.title, "kind": field.kind,
                 "choices": list(field.choices)}
                for field in resource.fields.fields
                if field.kind in DIMENSION_KINDS and field.filterable
            ],
            "measures": [
                {"name": field.name, "label": field.title}
                for field in resource.fields.fields
                if field.kind in MEASURE_KINDS
            ],
            "dates": [
                {"name": field.name, "label": field.title}
                for field in resource.fields.fields
                if field.kind == "datetime"
            ],
            "default_date": _default_date_field(resource),
        })

    return {
        "datasets": datasets,
        "aggregations": [
            {"key": key, "label": key.title(), "format": fmt}
            for key, fmt in AGGREGATIONS.items()
        ],
        "granularities": list(GRANULARITIES),
        "periods": [
            {"key": key, "label": _period_label(key), "days": days}
            for key, days in PERIODS.items()
        ]
        + [
            {"key": key, "label": label, "days": _calendar_days(key)}
            for key, label in CALENDAR_PERIODS.items()
        ],
    }


def _default_date_field(resource: Resource) -> str:
    """The date a period means for this dataset, when nobody said.

    The trend field the resource already declares, so "last 30 days" of orders
    means placed, not last-updated — which is the difference between revenue
    and edit activity.
    """
    if resource.insight.trend:
        return resource.insight.trend
    return "created_at" if "created_at" in resource.fields.by_name else ""


def _period_label(key: str) -> str:
    if key == "all_time":
        return "All time"
    if key == "custom":
        return "Custom range"
    if key in CALENDAR_PERIODS:
        return CALENDAR_PERIODS[key]
    days = PERIODS.get(key)
    return f"Last {days} days" if days else key.replace("_", " ")


def _calendar_days(key: str) -> int:
    """How many days a calendar period spans today, rounded up — for a client
    that sizes a chart's axis by the period's length."""
    start, end = resolve_range(key)
    return max(1, -(-int((end - start).total_seconds()) // 86400))
