"""Counting a filtered statement and its facet menus."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, func, select

from src.core.data.query.fields import FieldSet


def count_of(session, stmt: Select) -> int:
    """Total matching rows, without the LIMIT/OFFSET of the page itself.

    The limit is *stripped* rather than assumed absent. Every caller today
    counts before paging, so the promise held by convention — and a promise
    held by convention is one the next caller breaks, in the quietest way
    available: a footer reading "1–25 of 25" for a filtered set of four
    thousand.
    """
    return session.scalar(
        select(func.count()).select_from(stmt.limit(None).offset(None).subquery())
    ) or 0


def facets_for(
    session, stmt: Select, spec: FieldSet, *, limit: int = 50, newest: tuple[Any, int] | None = None
) -> dict[str, list[dict]]:
    """Distinct values and counts for each faceted column, under the *other*
    filters currently applied.

    Computed from the filtered statement so the menu shows what is reachable
    from where the user already is, rather than every value in the table. The
    statement is reused rather than rebuilt, which is what keeps facet counts
    honest: they can never disagree with the rows below them.
    """
    if newest is not None:
        return _facets_of_newest(session, stmt, spec, limit=limit, order_by=newest[0], rows=newest[1])
    out: dict[str, list[dict]] = {}
    for field_spec in spec.facets:
        column = field_spec.column
        counted = (
            stmt.with_only_columns(column, func.count(), maintain_column_froms=True)
            .group_by(column)
            .order_by(func.count().desc())
            .limit(limit)
        )
        out[field_spec.name] = [
            {"value": str(value), "count": count}
            for value, count in session.execute(counted).all()
            if value is not None
        ]
    return out


def _facets_of_newest(session, stmt: Select, spec: FieldSet, *, limit: int, order_by, rows: int):
    """Facets over the newest `rows` matching rows only.

    For an append-only table (the log): grouping every line ever kept grows
    with retention, and the menu is for "what is in what I'm looking at",
    which the newest lines answer. The window is read backwards along the
    `order_by` index, so its cost is bounded whatever the table's size.
    """
    recent = stmt.order_by(order_by.desc()).limit(rows).subquery()
    out: dict[str, list[dict]] = {}
    for field_spec in spec.facets:
        column = recent.c[field_spec.column.key]
        counted = select(column, func.count()).group_by(column).order_by(func.count().desc()).limit(limit)
        out[field_spec.name] = [
            {"value": str(value), "count": count}
            for value, count in session.execute(counted).all()
            if value is not None
        ]
    return out
