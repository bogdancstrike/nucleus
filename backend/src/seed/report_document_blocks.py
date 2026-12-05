"""The blocks of each seeded report document."""

from __future__ import annotations

from typing import Any


def _dimension(datasets: dict[str, Any], entity: str, *prefer: str) -> str | None:
    """The first dimension of `entity` whose name contains one of `prefer`, else its first."""
    dims = [d["name"] for d in (datasets.get(entity) or {}).get("dimensions", [])]
    for wanted in prefer:
        for name in dims:
            if wanted in name:
                return name
    return dims[0] if dims else None


def _blocks(entity: str, cadence: str, datasets: dict[str, Any], report_ids: list[str]) -> list[dict[str, Any]]:
    period = "last_7_days" if cadence == "weekly" else "last_30_days"
    span = "week" if cadence == "weekly" else "month"
    label = (datasets.get(entity) or {}).get("label", entity).lower()
    status = _dimension(datasets, entity, "status", "stage")
    second = _dimension(datasets, entity, "priority", "segment", "region", "industry", "type", "category")
    blocks: list[dict[str, Any]] = [
        {"kind": "HEADING", "text": "Summary", "level": 1},
        {"kind": "TEXT", "text": (
            f"This {span}'s {label} at a glance. The numbers below are live: they are recomputed every "
            f"time the document is rendered, so a copy printed today and one printed next {span} differ "
            "by exactly what changed."
        )},
        {"kind": "METRICS", "entity": entity, "caption": f"Headline numbers — {label}"},
        {"kind": "DIVIDER"},
        {"kind": "HEADING", "text": "Where things stand", "level": 2},
    ]
    if status:
        blocks.append({"kind": "CHART", "entity": entity, "chart": "bar", "dimension": status,
                       "aggregation": "count", "period": period, "show": "both",
                       "caption": f"{label.capitalize()} by {status.replace('_', ' ')}"})
    blocks.append({"kind": "CHART", "entity": entity, "chart": "line", "dimension": "created_at",
                   "granularity": "day" if cadence == "weekly" else "week", "aggregation": "count",
                   "period": period, "show": "chart", "caption": f"New {label} over the {span}"})
    if second and second != status:
        blocks.append({"kind": "CHART", "entity": entity, "chart": "pie", "dimension": second,
                       "aggregation": "count", "period": period, "show": "chart",
                       "caption": f"Share by {second.replace('_', ' ')}"})
    for report_id in report_ids[:2]:
        blocks.append({"kind": "REPORT", "report_id": report_id, "show": "both", "caption": ""})
    blocks += [
        {"kind": "PAGE_BREAK"},
        {"kind": "HEADING", "text": "The detail", "level": 2},
        {"kind": "TEXT", "text": "The most recent rows, newest first. The full list is one click away in the Data Explorer."},
        {"kind": "TABLE", "entity": entity, "sort": "created_at", "order": "desc", "limit": 15,
         "caption": f"Latest {label}"},
        {"kind": "SPACER", "size": "medium"},
        {"kind": "TEXT", "text": "Questions about these numbers go to the owner of this document."},
    ]
    return blocks
