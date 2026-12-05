"""Records placed on the map, folded by city."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Numeric, cast, func

from src.core.utils import geography
from src.core.http.errors import ValidationError
from src.services.analytics.analysis import period_window
from src.services.records.explorer import _base_statement, resource_for
from src.services.records.maps.mappables import _mappable
from src.services.records.maps.placing import _city_of, _fold, _metric, _placed


def places(session, args, *, principal) -> dict[str, Any]:
    """Where one dataset is, measured one way, over one period."""
    entry = _mappable().get(str((args or {}).get("dataset") or "customer"))
    if entry is None:
        raise ValidationError(
            "That dataset cannot be put on a map.",
            details={"available": sorted(_mappable())},
        )
    resource = resource_for(entry.key, principal=principal)
    key, label, column = _metric(entry, (args or {}).get("metric"))
    window = period_window((args or {}).get("period") or "all_time")

    statement = _base_statement(resource)
    if window.start is not None:
        statement = statement.where(resource.model.created_at >= window.start)
    if window.end is not None:
        statement = statement.where(resource.model.created_at <= window.end)

    statement, city = _placed(entry, resource, statement)
    measure = (
        func.count()
        if not column
        else func.coalesce(func.sum(cast(getattr(resource.model, column), Numeric)), 0)
    )

    rows = session.execute(
        statement.with_only_columns(city.label("city"), func.count().label("rows"),
                                    measure.label("value"))
        .group_by(city)
    ).all()

    total = 0
    measured = 0.0
    by_city: dict[str, dict[str, Any]] = {}
    unplaced = {"rows": 0, "value": 0.0}

    for row in rows:
        count = int(row.rows or 0)
        value = float(row.value or 0)
        total += count
        measured += value
        place = geography.place_for(_city_of(row.city))
        if place is None:
            unplaced["rows"] += count
            unplaced["value"] += value
            continue
        current = by_city.setdefault(
            place.city,
            {
                "city": place.city,
                "country": place.country,
                "map_name": geography.map_name(place.country),
                "region": place.region,
                "region_name": geography.region_name(place.region),
                "latitude": place.latitude,
                "longitude": place.longitude,
                "rows": 0,
                "value": 0.0,
            },
        )
        # Several sites in one city — "Berlin — Depot 4" and "Berlin — Office
        # 9" — are one dot, because that is what a dot on a world map can be.
        current["rows"] += count
        current["value"] += value

    points = sorted(by_city.values(), key=lambda item: -item["value"] or -item["rows"])

    return {
        "dataset": entry.key,
        "dataset_label": entry.label,
        "path": resource.path,
        "metric": {"key": key, "label": label, "field": column},
        "period": {
            "key": window.key,
            "from": window.start.isoformat() if window.start else None,
            "to": window.end.isoformat() if window.end else None,
        },
        "points": points,
        "countries": _fold(points, "map_name"),
        # Named, not coded: "NEU" in a table is a table written for whoever
        # built the seed.
        "regions": _fold(points, "region_name"),
        "total": total,
        "measured": measured,
        # Reported, never dropped. A map that silently omits rows answers a
        # different question from the list beside it.
        "unplaced": unplaced,
    }
