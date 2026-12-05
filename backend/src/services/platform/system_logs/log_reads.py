"""The log list, its tail, one line with its neighbours, and pruning."""

from __future__ import annotations

from typing import Any

from src.core.utils.pagination import envelope, parse_page
from src.core.data.query import apply_filters, apply_sort, count_of, facets_for
from src.services.platform.system_logs.log_filters import PERMISSION, _apply_severity
from src.services.platform.system_logs.log_catalogue import (
    DEFAULT_COLUMNS,
    _fields,
    _statement,
    summarise,
)


#: Facet menus count the newest this-many matching lines, not every line kept.
FACET_WINDOW = 20_000


def _logged_at():
    from src.models.platform import SystemLog

    return SystemLog.logged_at


def listing(session, args, *, principal) -> dict[str, Any]:
    """One page of the log, filtered and faceted in PostgreSQL (§71)."""
    principal.require(PERMISSION)
    fields = _fields()
    page = parse_page(args, default_sort="logged_at")

    statement = _apply_severity(apply_filters(_statement(), args, fields), args)
    total = count_of(session, statement)
    facets = facets_for(session, statement, fields, newest=(_logged_at(), FACET_WINDOW))
    statement = apply_sort(statement, page, fields, default="logged_at")
    rows = session.scalars(statement.offset(page.offset).limit(page.page_size)).all()

    return envelope(
        [summarise(row) for row in rows],
        total,
        page,
        fields=fields.describe(),
        facets=facets,
        facet_window=FACET_WINDOW,
        columns=list(DEFAULT_COLUMNS),
    )
