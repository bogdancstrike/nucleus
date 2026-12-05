"""Exporting the audit ledger as a file, with the columns chosen."""

from __future__ import annotations

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_page
from src.core.data.query import FieldSet, apply_filters, apply_sort
from src.services.platform.audit.serializers import summarise
from src.services.platform.audit.ledger import (
    DEFAULT_COLUMNS,
    EXPORT_PERMISSION,
    LEDGER_PERMISSION,
    _fields,
    _statement,
)


#: What an export carries by default — the columns on screen, plus the three an
#: investigation needs and a table has no room for.
EXPORT_COLUMNS = (
    *DEFAULT_COLUMNS,
    "actor_role",
    "impersonator_label",
    "resource_id",
    "correlation_id",
    "message",
)


def export(args, *, principal):
    """The ledger as a file, under exactly the filters on screen (§30).

    Deliberately *not* handed a session: the rows are streamed after this
    returns, so `core/files/export.stream_rows` opens one of its own. The statement
    is the same one `listing` builds, minus its page — which is what makes the
    file and the screen provably the same question.
    """
    principal.require(LEDGER_PERMISSION)
    principal.require(EXPORT_PERMISSION)
    from src.core.files import export as writer

    fields = _fields()
    fmt = writer.parse_format(args.get("format"))
    page = parse_page(args, default_sort="occurred_at")

    statement = apply_filters(_statement(), args, fields)
    statement = apply_sort(statement, page, fields, default="occurred_at")

    columns = [
        writer.Column(name, fields.by_name[name].title)
        for name in _export_columns(args, fields)
    ]
    # Counted before a byte is written. This is the export the truncation was
    # first noticed on: 1042 rows arriving as 1001 one run and 1008 the next.
    # That cause was fixed; a *ceiling* silently cutting the file was not.
    writer.refuse_if_truncated(statement, fmt=fmt, what="audit entries")
    rows = writer.stream_rows(statement, limit=writer.limit_for(fmt))
    return writer.response(
        (summarise(row) for row in rows), columns, fmt=fmt, stem="audit-log"
    )


def _export_columns(args, fields: FieldSet) -> list[str]:
    """The columns to write, defaulting to a row somebody can actually read.

    An export of every declared field is a spreadsheet with a horizontal
    scrollbar and no story; an export of the six on screen is the thing the
    reader was looking at.
    """
    raw = str(args.get("columns") or "").strip()
    if not raw:
        return list(EXPORT_COLUMNS)
    requested = [name.strip() for name in raw.split(",") if name.strip()]
    unknown = [name for name in requested if name not in fields.by_name]
    if unknown:
        raise ValidationError("Unknown export column.", details={"columns": unknown})
    return requested or list(EXPORT_COLUMNS)
