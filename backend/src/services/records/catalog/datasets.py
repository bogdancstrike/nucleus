"""The data catalogue: every dataset, one dataset, and its field profiles."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.data import cache
from src.core.utils.clock import iso
from src.core.http.errors import ValidationError
from src.services.records.explorer import Resource, resources
from src.services.records.catalog.dataset_notes import _field_entry, _notes

#: Profiling scans every row, so the answer is held briefly rather than
#: recomputed per keystroke. Short enough that a reseed shows up quickly.
PROFILE_TTL = 300


def catalogue(session, *, principal, refresh: bool = False) -> dict[str, Any]:
    """Every dataset the caller may read, profiled."""
    visible = [item for item in resources().values() if principal.can(item.permission)]
    items = [
        cache.cached(
            "catalog",
            {"resource": resource.key},
            lambda resource=resource: _profile(session, resource),
            ttl=PROFILE_TTL,
        )
        if not refresh
        else _profile(session, resource)
        for resource in visible
    ]
    return {
        "items": items,
        "total": len(items),
        "field_count": sum(len(item["fields"]) for item in items),
        "record_count": sum(item["record_count"] for item in items),
    }


def dataset(session, key: Any, *, principal) -> dict[str, Any]:
    """One dataset's entry, for a deep link into the catalogue."""
    resource = resources().get(str(key or ""))
    if resource is None:
        raise ValidationError(
            "Unknown dataset.",
            details={"resource_type": str(key or ""), "available": sorted(resources())},
        )
    principal.require(resource.permission)
    return cache.cached(
        "catalog", {"resource": resource.key},
        lambda: _profile(session, resource), ttl=PROFILE_TTL,
    )


def _profile(session, resource: Resource) -> dict[str, Any]:
    """Count, fill rates and freshness for one dataset, in two queries."""
    model = resource.model
    deleted = getattr(model, "deleted_at", None)
    live = [] if deleted is None else [deleted.is_(None)]

    # Every column's non-NULL count in one pass. A query per field would be
    # forty round trips to say the same thing.
    aggregates = [func.count().label("rows")]
    for spec in resource.fields.fields:
        aggregates.append(func.count(spec.column).label(f"n_{spec.name}"))
    if hasattr(model, "updated_at"):
        aggregates.append(func.max(model.updated_at).label("newest"))
        aggregates.append(func.min(model.updated_at).label("oldest"))

    row = session.execute(select(*aggregates).where(*live)).one()
    total = int(row.rows or 0)

    fields = [
        _field_entry(spec, getattr(row, f"n_{spec.name}", 0), total)
        for spec in resource.fields.fields
    ]

    return {
        "key": resource.key,
        "label": resource.label,
        "description": resource.description,
        "permission": resource.permission,
        "record_count": total,
        "default_sort": resource.default_sort,
        "default_columns": list(resource.default_columns),
        "updated_at": iso(getattr(row, "newest", None)),
        "created_at": iso(getattr(row, "oldest", None)),
        "searchable_fields": [spec.name for spec in resource.fields.searchable],
        "facet_fields": [spec.name for spec in resource.fields.facets],
        "fields": fields,
        "notes": _notes(resource, fields, total, getattr(row, "newest", None)),
    }
