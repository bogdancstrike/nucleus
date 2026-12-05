"""The `map` component: records placed by city, or places the spec names itself.

Bound through the records map service (`services/records/maps`) — the same
gazetteer, the same permission-checked read, the same "unplaced" count — so
a map on an insight agrees with the Map page. A model may instead write the
places by hand (`points`), for an answer about somewhere no record lives.
"""

from __future__ import annotations

import math
from typing import Any

from src.services.analytics.insights.spec.props import _prop, _text
from src.services.analytics.insights.spec.vocabulary import MAX_TEXT

#: Pins on one map.
MAX_POINTS = 30

#: Periods a map's query may cover (the map service's own vocabulary).
PERIODS = ("all_time", "last_30_days", "last_90_days", "last_365_days", "this_year", "this_month")


def clean(item: dict[str, Any]) -> dict[str, Any] | None:
    """`{"places": query}` or `{"data": {"points": [...]}}`, or None when neither is usable."""
    raw = item.get("places")
    if isinstance(raw, dict) and isinstance(raw.get("dataset"), str) and raw["dataset"].strip():
        query = {"dataset": raw["dataset"].strip()[:40]}
        if isinstance(raw.get("metric"), str) and raw["metric"].strip():
            query["metric"] = raw["metric"].strip()[:40]
        if raw.get("period") in PERIODS:
            query["period"] = raw["period"]
        return {"places": query}
    points = [p for p in (_point(p) for p in (item.get("points") or [])[:MAX_POINTS]) if p] \
        if isinstance(item.get("points"), list) else []
    return {"data": {"points": points}} if points else None


def _point(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    lat, lon = _number(raw.get("lat")), _number(raw.get("lon"))
    name = _text(raw.get("name"), MAX_TEXT)
    if lat is None or lon is None or not name or abs(lat) > 90 or abs(lon) > 180:
        return None
    point = {"name": name, "lat": lat, "lon": lon}
    if (value := _prop(raw.get("value"), "scalar")) is not None:
        point["value"] = value
    if subtitle := _text(raw.get("subtitle") or raw.get("description"), MAX_TEXT):
        point["subtitle"] = subtitle
    return point


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return float(value)


def bind(session, node: dict[str, Any], principal) -> dict[str, Any]:
    """The query's records folded by city, as pins — largest first."""
    from src.services.records.maps.places_view import places

    result = places(session, node["places"], principal=principal)
    measured = bool(result["metric"]["field"])
    return {
        "dataset": result["dataset"], "dataset_label": result["dataset_label"], "path": result["path"],
        "measure": result["metric"]["label"], "matched": result["total"],
        "points": [{"name": p["city"], "subtitle": p["country"], "lat": p["latitude"], "lon": p["longitude"],
                    "value": p["value"] if measured else p["rows"]} for p in result["points"][:MAX_POINTS]],
        "unplaced": result["unplaced"]["rows"],
    }
