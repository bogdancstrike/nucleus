"""Shaping one analysis result into the data each component family draws.

`binding.bind` runs the query; these turn its rows into what the client's
renderer reads, one family at a time: a chart takes categories × series, a
ranking takes labelled items, a table takes columns and rows.
"""

from __future__ import annotations

from typing import Any

from src.services.analytics.insights.spec.vocabulary import MAX_INLINE_ITEMS, MAX_ROWS


def table(result: dict[str, Any], common: dict[str, Any]) -> dict[str, Any]:
    measures, dims = result["measures"], result["dimensions"]
    columns = [{"key": f"d{i}", "label": d["label"]} for i, d in enumerate(dims)]
    columns += [{"key": m["key"], "label": m["label"].capitalize(), "numeric": True} for m in measures]
    rows = []
    for row in result["rows"]:
        entry = {f"d{i}": label for i, label in enumerate(row["keys"])}
        entry.update(row["values"])
        rows.append(entry)
    return {**common, "columns": columns, "rows": rows[:50], "totals": result["totals"]}


def comparison(result: dict[str, Any], common: dict[str, Any]) -> dict[str, Any]:
    first = result["measures"][0]["key"]
    return {**common, "items": [{"label": " · ".join(row["keys"]) or "All", "value": row["values"].get(first)}
                                for row in result["rows"][:12]]}


def ranking(result: dict[str, Any], common: dict[str, Any]) -> dict[str, Any]:
    first = result["measures"][0]["key"]
    return {**common, "items": [{"title": " · ".join(row["keys"]) or "All", "value": row["values"].get(first)}
                                for row in result["rows"][:MAX_ROWS]]}


def timeline(result: dict[str, Any], common: dict[str, Any]) -> dict[str, Any]:
    measure = result["measures"][0]
    return {**common, "events": [{"date": row["keys"][0] if row["keys"] else "",
                                  "title": f"{row['values'].get(measure['key'])} {measure['label']}"}
                                 for row in result["rows"][:MAX_INLINE_ITEMS]]}


def chart(result: dict[str, Any], common: dict[str, Any]) -> dict[str, Any]:
    """Categories from the first dimension; series from the measures, or from
    the second dimension when there is one."""
    rows, dims, measures = result["rows"], result["dimensions"], result["measures"]
    first = measures[0]["key"]
    categories: list[str] = []
    for row in rows:
        label = row["keys"][0] if row["keys"] else "All"
        if label not in categories:
            categories.append(label)
    if len(dims) > 1:
        names: list[str] = []
        for row in rows:
            if len(row["keys"]) > 1 and row["keys"][1] not in names:
                names.append(row["keys"][1])
        cells = {tuple(r["keys"][:2]): r["values"].get(first) for r in rows}
        series = [{"name": name, "values": [cells.get((category, name), 0) for category in categories]}
                  for name in names[:8]]
    else:
        series = [{"name": m["label"].capitalize(), "values": [row["values"].get(m["key"]) for row in rows]}
                  for m in measures]
    if result.get("other") and len(dims) == 1:
        categories.append("Other")
        for item, measure in zip(series, measures, strict=False):
            item["values"].append(result["other"]["values"].get(measure["key"]))
    return {**common, "categories": categories, "series": series, "totals": result["totals"],
            "granularity": dims[0]["granularity"] if dims else ""}
