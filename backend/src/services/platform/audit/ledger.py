"""The audit ledger: list and export."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, select

from src.core.audit import ACTIONS, RESULTS
from src.core.utils.pagination import envelope, parse_page
from src.core.data.query import (
    Field,
    FieldSet,
    apply_filters,
    apply_sort,
    count_of,
    facets_for,
)
from src.services.platform.audit.serializers import summarise

#: The permission the ledger requires. The per-record timeline asks for less —
#: see `timeline` — because reading the history of a record you may already
#: read is not the same privilege as reading everything anybody has ever done.
LEDGER_PERMISSION = "audit.view"


TIMELINE_PERMISSION = "records.view"


#: Reading the ledger and taking a copy of it off the platform are two
#: different privileges, and the second is the one that leaves the building.
EXPORT_PERMISSION = "records.export"


#: A timeline is a detail-page panel, not a data export.
MAX_TIMELINE = 200


def _fields() -> FieldSet:
    """Built lazily so importing this module does not pull the models at boot."""
    from src.models.platform import AuditLog

    return FieldSet(
        Field("occurred_at", AuditLog.occurred_at, kind="datetime", label="When"),
        Field("action", AuditLog.action, kind="enum", facet=True, choices=ACTIONS),
        Field("result", AuditLog.result, kind="enum", facet=True, choices=RESULTS),
        Field("resource_type", AuditLog.resource_type, kind="enum", facet=True,
              label="Resource type"),
        Field("resource_id", AuditLog.resource_id, label="Resource ID"),
        Field("resource_label", AuditLog.resource_label, searchable=True, label="Resource"),
        Field("actor_label", AuditLog.actor_label, searchable=True, facet=True, label="Actor"),
        Field("actor_role", AuditLog.actor_role, kind="enum", facet=True, label="Actor role"),
        Field("actor_id", AuditLog.actor_id, kind="uuid", label="Actor ID"),
        Field("impersonated", AuditLog.impersonated, kind="bool", label="Impersonated"),
        Field("impersonator_label", AuditLog.impersonator_label, searchable=True,
              label="Impersonator"),
        Field("correlation_id", AuditLog.correlation_id, searchable=True, label="Correlation ID"),
        Field("ip_address", AuditLog.ip_address, facet=True, label="IP address"),
        Field("message", AuditLog.message, searchable=True),
        Field("changed_fields", AuditLog.changed_fields, kind="array", label="Changed fields"),
        Field("id", AuditLog.id, kind="uuid", label="Entry ID"),
    )


#: Columns the explorer shows before anybody configures it.
DEFAULT_COLUMNS = (
    "occurred_at", "actor_label", "action", "resource_type", "resource_label", "result",
)


def _statement() -> Select:
    from src.models.platform import AuditLog

    return select(AuditLog)


def catalogue(session, *, principal) -> dict[str, Any]:
    """The filter vocabulary, from the same declaration the SQL is built from."""
    principal.require(LEDGER_PERMISSION)
    fields = _fields()
    return {
        "fields": fields.describe(),
        "default_columns": list(DEFAULT_COLUMNS),
        "default_sort": "occurred_at",
        "actions": list(ACTIONS),
        "results": list(RESULTS),
        "total": count_of(session, _statement()),
    }


def listing(session, args, *, principal) -> dict[str, Any]:
    """One page of the ledger, filtered and faceted in PostgreSQL (§71)."""
    principal.require(LEDGER_PERMISSION)
    fields = _fields()
    page = parse_page(args, default_sort="occurred_at")

    statement = apply_filters(_statement(), args, fields)
    total = count_of(session, statement)
    facets = facets_for(session, statement, fields)
    statement = apply_sort(statement, page, fields, default="occurred_at")
    rows = session.scalars(statement.offset(page.offset).limit(page.page_size)).all()

    return envelope(
        [summarise(row) for row in rows],
        total,
        page,
        fields=fields.describe(),
        facets=facets,
        columns=list(DEFAULT_COLUMNS),
    )
