"""One cleaner per block kind a report document may hold.

Shallow beyond the kind and the references, deliberately: a `TABLE` block's
filters are executed by the explorer, which validates them properly, and
re-deriving what a dataset may be filtered by here would be a second copy of
the field catalogue.

To add a block kind: add it to `vocabulary.BLOCK_KINDS`, write a cleaner here
that copies what it needs from `entry` into `block`, and list it in `CLEANERS`.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from src.core.files import documents
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.analytics.report_documents.vocabulary import (
    CHART_KINDS,
    DEFAULT_TABLE_ROWS,
    MAX_TABLE_ROWS,
    SHOW_MODES,
)
from src.services.records import explorer
from src.core.utils.cleaners import string_of


def _whole(raw: Any, default: int) -> int:
    """A whole number from the payload, or the default for anything else.

    `int("two")` used to escape as a 500; a block's level or row limit is a
    presentation hint, so a value that is not a number falls back quietly.
    """
    try:
        return int(raw) if raw not in (None, "") else default
    except (TypeError, ValueError):
        return default


def _caption(entry: dict[str, Any], block: dict[str, Any]) -> None:
    block["caption"] = string_of(entry.get("caption"), field="caption")[:200]


def _show(entry: dict[str, Any], block: dict[str, Any], default: str) -> None:
    show = string_of(entry.get("show"), field="show") or default
    block["show"] = show if show in SHOW_MODES else default


def _entity(entry: dict[str, Any], block: dict[str, Any], principal) -> None:
    """The dataset a block reads, checked to exist and to be readable."""
    entity = string_of(entry.get("entity"), field="entity").strip()
    if entity:
        explorer.resource_for(entity, principal=principal)
        block["entity"] = entity


def _filters(entry: dict[str, Any], block: dict[str, Any], what: str) -> None:
    filters = entry.get("filters")
    if filters is not None and not isinstance(filters, dict):
        raise ValidationError(f"A {what} block's filters must be an object.")
    block["filters"] = filters or {}


def _heading(entry, block, principal) -> None:
    block["text"] = string_of(entry.get("text"), field="text")[:200]
    level = _whole(entry.get("level"), 2)
    block["level"] = level if level in (1, 2, 3) else 2


def _text(entry, block, principal) -> None:
    block["text"] = string_of(entry.get("text"), field="text")[:8000]


def _spacer(entry, block, principal) -> None:
    size = string_of(entry.get("size"), field="size") or "medium"
    block["size"] = size if size in documents.SPACER_POINTS else "medium"


def _report(entry, block, principal) -> None:
    reference = string_of(entry.get("report_id"), field="report_id").strip()
    if reference:
        # Parsed, not resolved: whether the reader may *see* that report is
        # decided when the document is rendered, by the endpoint that owns it.
        # A check here goes stale the moment its owner changes the audience.
        block["report_id"] = str(parse_uuid(reference, field="report_id"))
    _show(entry, block, "both")
    _caption(entry, block)


def _chart(entry, block, principal) -> None:
    _entity(entry, block, principal)
    chart = string_of(entry.get("chart"), field="chart") or "bar"
    block["chart"] = chart if chart in CHART_KINDS else "bar"
    for key in ("dimension", "granularity", "stack", "measure", "period"):
        value = string_of(entry.get(key), field=key).strip()[:64]
        if value:
            block[key] = value
    aggregation = (string_of(entry.get("aggregation"), field="aggregation") or "count").strip()
    block["aggregation"] = aggregation[:16] or "count"
    _show(entry, block, "chart")
    _filters(entry, block, "chart")
    _caption(entry, block)


def _table(entry, block, principal) -> None:
    _entity(entry, block, principal)
    columns = entry.get("columns")
    if isinstance(columns, list):
        block["columns"] = [str(column)[:64] for column in columns][:12]
    _filters(entry, block, "table")
    block["sort"] = string_of(entry.get("sort"), field="sort")[:64]
    block["order"] = "asc" if string_of(entry.get("order"), field="order") == "asc" else "desc"
    block["limit"] = min(MAX_TABLE_ROWS, max(1, _whole(entry.get("limit"), DEFAULT_TABLE_ROWS) or DEFAULT_TABLE_ROWS))
    _caption(entry, block)


def _metrics(entry, block, principal) -> None:
    _entity(entry, block, principal)
    metrics = entry.get("metrics")
    if isinstance(metrics, list):
        block["metrics"] = [str(key)[:64] for key in metrics][:6]
    _filters(entry, block, "metrics")
    _caption(entry, block)


def _bare(entry, block, principal) -> None:
    """A divider or a page break: nothing to it but its kind."""


Cleaner = Callable[[dict[str, Any], dict[str, Any], Any], None]

CLEANERS: dict[str, Cleaner] = {
    "HEADING": _heading, "TEXT": _text, "SPACER": _spacer, "REPORT": _report,
    "CHART": _chart, "TABLE": _table, "METRICS": _metrics,
    "DIVIDER": _bare, "PAGE_BREAK": _bare,
}
