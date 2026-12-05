"""Binding live data into a spec."""

from __future__ import annotations

import copy
from datetime import timedelta
from typing import Any

from src.core.http.errors import ApiError
from src.services.analytics import analysis
from src.services.analytics.insights.spec import mapping, shaping
from src.services.analytics.insights.spec.vocabulary import RANKINGS, SCALARS
from src.services.records import explorer


def bind(session, spec: dict[str, Any], *, principal) -> tuple[dict[str, Any], list[str]]:
    """The spec with every query's data inlined, read as `principal`."""
    rendered = copy.deepcopy(spec)
    errors: list[str] = []
    for node in _walk(rendered["blocks"]):
        try:
            if "query" in node:
                node["data"] = _bind_query(session, node, principal)
            elif "records" in node:
                node["data"] = _bind_records(session, node, principal)
            elif "places" in node:
                node["data"] = mapping.bind(session, node, principal)
        except (ApiError, ValueError, TypeError, KeyError) as exc:
            message = getattr(exc, "message", None) or str(exc) or type(exc).__name__
            node["error"] = str(message)[:300]
            errors.append(f"{node.get('title') or node.get('label') or node['type']}: {node['error']}")
    return rendered, errors


def _walk(blocks: list[dict[str, Any]]):
    for node in blocks:
        yield node
        if node["type"] == "section":
            yield from _walk(node.get("blocks") or [])


def _analysis_payload(query: dict[str, Any]) -> dict[str, Any]:
    payload = {"resource_type": query["dataset"], "dimensions": query.get("dimensions") or [],
               "measures": query.get("measures") or []}
    for key in ("period", "date_field", "filters", "limit"):
        if key in query:
            payload[key] = query[key]
    return payload


def _bind_query(session, node: dict[str, Any], principal) -> dict[str, Any]:
    query = node["query"]
    kind = node["type"]
    if kind in SCALARS:
        query = {**query, "dimensions": []}
    result = analysis.run(session, _analysis_payload(query), principal=principal)
    measures = result["measures"]
    first = measures[0]["key"]
    common = {"dataset": result["resource_type"], "dataset_label": result["resource_label"],
              "path": result["path"], "description": result["description"], "matched": result["matched"]}

    if kind in SCALARS:
        value = result["totals"].get(first)
        out = {**common, "value": value, "measure": measures[0]["label"]}
        if kind == "kpi" and node.get("compare") and result["period"]["from"] and result["period"]["to"]:
            out["previous"] = _previous(session, query, result, first, principal)
            if isinstance(out["previous"], (int, float)) and out["previous"]:
                out["delta"] = round((float(value or 0) - out["previous"]) / abs(out["previous"]) * 100, 1)
        if kind != "kpi" and "max" not in node:
            out["max"] = None
        return out

    if kind == "table":
        return shaping.table(result, common)
    if kind == "comparison":
        return shaping.comparison(result, common)
    if kind in RANKINGS:
        return shaping.ranking(result, common)
    if kind == "timeline":
        return shaping.timeline(result, common)
    return shaping.chart(result, common)


def _previous(session, query: dict[str, Any], result: dict[str, Any], key: str, principal) -> Any:
    """The same number over the window just before, for a KPI's delta."""
    from datetime import datetime

    start = datetime.fromisoformat(result["period"]["from"])
    end = datetime.fromisoformat(result["period"]["to"])
    span = end - start
    payload = _analysis_payload({**query, "dimensions": []})
    payload["period"] = {"key": "previous", "from": (start - span).isoformat(),
                         "to": (start - timedelta(microseconds=1)).isoformat(),
                         "field": result["period"]["field"]}
    previous = analysis.run(session, payload, principal=principal)
    return previous["totals"].get(key)


def _bind_records(session, node: dict[str, Any], principal) -> dict[str, Any]:
    records = node["records"]
    resource = explorer.resource_for(records["dataset"], principal=principal)
    columns = records.get("columns") or list(resource.default_columns)[:5]
    payload = {"resource_type": resource.key, "columns": columns, "filters": records.get("filters") or {},
               "page": 1, "page_size": records.get("limit", 8),
               "sort": records.get("sort") or resource.default_sort, "order": records.get("order", "desc")}
    result = explorer.run(session, payload, principal=principal)
    labels = {f["name"]: f.get("label") or f["name"] for f in result["fields"]}
    common = {"dataset": resource.key, "dataset_label": resource.label, "path": resource.path,
              "matched": result["total"]}
    items = result["items"]
    if node["type"] == "table":
        return {**common, "columns": [{"key": c, "label": labels.get(c, c)} for c in result["columns"]],
                "rows": [{**row, "href": f"{resource.path}/{row['id']}"} for row in items]}
    if node["type"] == "timeline":
        date_field = records.get("date_field") or records.get("sort") or resource.default_sort
        return {**common, "events": [{"date": str(row.get(date_field) or "")[:10],
                                      "title": str(row.get(resource.title_field) or row.get("reference") or ""),
                                      "text": str(row.get(resource.status_field) or ""),
                                      "href": f"{resource.path}/{row['id']}"} for row in items]}
    return {**common, "items": [{"title": str(row.get(resource.title_field) or row.get("id")),
                                 "subtitle": " · ".join(str(row.get(c)) for c in columns
                                                        if c not in (resource.title_field, "id") and row.get(c) not in (None, ""))[:200],
                                 "status": row.get(resource.status_field),
                                 "href": f"{resource.path}/{row['id']}"} for row in items]}
