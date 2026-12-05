"""Shared fixtures and helpers for the rules tests."""

from __future__ import annotations

from sqlalchemy import Column, DateTime, Integer, MetaData, String, Table, select

from src.core.data.query import Field, FieldSet
from src.core.data.rules import compile_tree


_metadata = MetaData()


_records = Table(
    "records", _metadata,
    Column("id", Integer, primary_key=True),
    Column("title", String),
    Column("status", String),
    Column("score", Integer),
    Column("seen_at", DateTime(timezone=True)),
)


FIELDS = FieldSet(
    Field("title", _records.c.title, searchable=True),
    Field("status", _records.c.status, kind="enum", choices=("OPEN", "DONE")),
    Field("score", _records.c.score, kind="number"),
    Field("seen_at", _records.c.seen_at, kind="datetime", label="Seen"),
)


def rule(field: str, operator: str, *values):
    return {"type": "rule", "properties": {"field": field, "operator": operator, "value": list(values)}}


def group(conjunction: str, *children, negated: bool = False):
    return {
        "type": "group",
        "properties": {"conjunction": conjunction, "not": negated},
        "children1": {f"child-{index}": child for index, child in enumerate(children)},
    }


def sql_of(tree) -> str:
    predicate = compile_tree(tree, FIELDS)
    assert predicate is not None
    return str(select(_records).where(predicate).compile(compile_kwargs={"literal_binds": True}))
