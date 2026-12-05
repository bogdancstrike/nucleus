"""Documents and references: values that point at something or carry a list."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import func, select

from src.core.http.errors import NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.data.query import Field


#: A checklist longer than this is a project, not a card (§18).
MAX_ITEMS = 50


#: One to-do line. Longer than this and it belongs in the description.
MAX_ITEM_CHARS = 200


def _document(field: Field, raw: Any) -> Any:
    """A JSON field, validated as the shape the page actually renders.

    Only lists of `{text, done}` today, because the one declared JSON writable
    is a checklist. Storing whatever arrives would make the column a place any
    client could put anything — which is how a JSONB column becomes a second,
    undocumented schema.
    """
    if not isinstance(raw, (list, tuple)):
        raise ValidationError(
            f"{field.title} must be a list of items.", details={"field": field.name}
        )
    if len(raw) > MAX_ITEMS:
        raise ValidationError(
            f"{field.title} holds at most {MAX_ITEMS} items.",
            details={"field": field.name, "count": len(raw), "maximum": MAX_ITEMS},
        )

    items = []
    for entry in raw:
        if not isinstance(entry, dict):
            raise ValidationError(
                f"Each {field.title.lower()} item must be an object.",
                details={"field": field.name},
            )
        text = str(entry.get("text") or "").strip()
        if not text:
            raise ValidationError(
                f"A {field.title.lower()} item needs text.", details={"field": field.name}
            )
        if len(text) > MAX_ITEM_CHARS:
            raise ValidationError(
                f"A {field.title.lower()} item is at most {MAX_ITEM_CHARS} characters.",
                details={"field": field.name, "length": len(text)},
            )
        items.append({"text": text, "done": bool(entry.get("done", False))})
    return items


def _reference(session, field: Field, raw: Any) -> UUID:
    """A foreign key, checked against the table the schema says it points at."""
    value = parse_uuid(raw, field=field.name)
    target = _target_of(field)
    if target is None:  # pragma: no cover - a declared uuid that is not an FK
        return value

    model, column = target
    statement = select(func.count()).select_from(model).where(column == value)
    deleted = getattr(model, "deleted_at", None)
    if deleted is not None:
        statement = statement.where(deleted.is_(None))
    if not session.scalar(statement):
        raise NotFoundError(
            f"No {field.title.removesuffix(' ID').lower()} with that id.",
            details={"field": field.name, "value": str(value)},
        )
    return value


def _target_of(field: Field) -> tuple[Any, Any] | None:
    """The (model, primary key column) a foreign-key field points at.

    Read off the column's own `ForeignKey` rather than a mapping kept here: a
    second description of the schema is wrong the first time anybody migrates.
    """
    from src.models.base import Base

    keys = getattr(field.column, "foreign_keys", set()) or set()
    for key in keys:
        table = key.column.table
        for mapper in Base.registry.mappers:
            if mapper.local_table is not None and mapper.local_table.name == table.name:
                return mapper.class_, getattr(mapper.class_, key.column.name)
    return None
