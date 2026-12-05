"""Which records a comparison is of, and whether they may be compared."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid


#: The most records one comparison may hold.
#:
#: Not a technical limit. Five columns of thirty fields is a page somebody
#: already scrolls sideways, and the whole value of the view is that two
#: values can be read against each other without moving the eye far.
MAX_RECORDS = 5


#: The fewest. One record compared with nothing is the detail page, and
#: answering it here would be a second, worse detail page.
MIN_RECORDS = 2


def _identifiers(raw: Any) -> list:
    """The ids asked for: parsed, de-duplicated, order kept, count checked."""
    if isinstance(raw, str):
        parts = [piece.strip() for piece in raw.split(",") if piece.strip()]
    elif isinstance(raw, (list, tuple)):
        parts = [str(piece).strip() for piece in raw if str(piece).strip()]
    else:
        parts = []

    seen: list = []
    for part in parts:
        identifier = parse_uuid(part, field="ids")
        # De-duplicated rather than refused: a selection that names one record
        # twice is a client's mistake, and comparing a record with itself would
        # produce a table where nothing differs and nothing is wrong.
        if identifier not in seen:
            seen.append(identifier)

    if len(seen) < MIN_RECORDS:
        raise ValidationError(
            f"A comparison needs at least {MIN_RECORDS} records.",
            details={"ids": len(seen), "minimum": MIN_RECORDS},
        )
    if len(seen) > MAX_RECORDS:
        raise ValidationError(
            f"{len(seen)} records is more than {MAX_RECORDS} can be read side by side. "
            "Compare fewer.",
            details={"ids": len(seen), "limit": MAX_RECORDS},
        )
    return seen


def _comparable(value: Any) -> Any:
    """A value in a form two of them can be compared and hashed in.

    Lists and objects arrive from JSONB columns and are not hashable; their
    serialised form is, and it is also what the page shows — so two records
    whose tags read the same are the same here.
    """
    if isinstance(value, (list, dict)):
        import json

        return json.dumps(value, sort_keys=True, default=str)
    return value
