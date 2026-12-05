"""Which tables a reference field may point at, bound once the registry exists."""

from __future__ import annotations

from typing import Any, Callable

from src.core.data.query import Field


#: Datasets that are pickable but not explorable. People have a directory of
#: their own (`/api/directory/people`), which is the business card a viewer is
#: allowed to see rather than the user administration record.
_PICKABLE_TABLES = {"users": "user"}


#: The dataset registry, bound by `explorer.registry` when it loads: a field
#: names the dataset its foreign key points at without the model importing the
#: registry that is built from it.
_registry: Callable[[], dict[str, Any]] = dict


def bind_registry(provider: Callable[[], dict[str, Any]]) -> None:
    global _registry
    _registry = provider


def references_of(field: Field) -> str:
    """Which dataset a foreign-key column points at, named as a picker wants it.

    Derived from the schema, never listed here: the column already carries its
    `ForeignKey`, and a second table-to-dataset mapping kept by hand is wrong
    the first time anybody adds a relation.
    """
    for key in getattr(field.column, "foreign_keys", set()) or set():
        table = key.column.table.name
        if table in _PICKABLE_TABLES:
            return _PICKABLE_TABLES[table]
        for resource in _registry().values():
            if getattr(resource.model, "__tablename__", "") == table:
                return resource.key
    return ""
