"""Turning a resolved report or chart into a table, and saying why one could not be."""

from __future__ import annotations

from typing import Any


def _measure_of(block: dict[str, Any]) -> dict[str, Any]:
    """What a chart block counts, or sums, or averages.

    Counting rows is the default because it is the only measure every dataset
    can answer — a block that defaulted to summing would need a numeric column
    chosen before it could draw anything at all.
    """
    aggregation = str(block.get("aggregation") or "count")
    field = str(block.get("measure") or "")
    if aggregation == "count" or not field:
        return {"aggregation": "count"}
    return {"aggregation": aggregation, "field": field}


def _tabulate(result: dict[str, Any]) -> tuple[list[str], list[list[str]]]:
    """An analysis result as a table — the grouping, then each measure."""
    dimensions = result.get("dimensions") or []
    measures = result.get("measures") or []
    columns = [str(item.get("label") or item.get("key") or "Group") for item in dimensions]
    columns += [str(item.get("label") or item.get("key") or "Value") for item in measures]

    rows: list[list[str]] = []
    for entry in result.get("rows") or []:
        keys = [str(value) for value in (entry.get("keys") or [])]
        values = [_number(entry.get("values", {}).get(item.get("key"))) for item in measures]
        rows.append(keys + values)
    return columns, rows


def _number(value: Any) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "" if value is None else str(value)
    return f"{number:,.0f}" if number == int(number) else f"{number:,.2f}"


def _why(what: str, error: Exception) -> str:
    """Why one block is a sentence instead of a table.

    Named rather than generic: a document with "could not be rendered" in it
    sends somebody to a developer, and "your role does not include orders" is
    something they can act on themselves (§34, §76).
    """
    message = str(getattr(error, "message", "") or error) or f"this {what} could not be read"
    return f"[{message}]"
