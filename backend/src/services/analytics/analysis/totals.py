"""The totals row of an analysis: grand totals and shares."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Numeric, cast, func, select

from src.core.http.errors import ValidationError
from src.services.analytics.analysis.vocabulary import (
    DEFAULT_LIMIT,
    MAX_LIMIT,
    TIMESERIES_LIMIT,
    Measure,
)


def _filter_args(payload: dict[str, Any]) -> dict[str, Any]:
    filters = payload.get("filters") or {}
    if not isinstance(filters, dict):
        raise ValidationError("filters must be an object.")
    args = dict(filters)
    if payload.get("query_text"):
        args["q"] = payload["query_text"]
    return args


def _limit(payload: dict[str, Any], over_time: bool = False) -> int:
    ceiling = TIMESERIES_LIMIT if over_time else MAX_LIMIT
    try:
        limit = int(payload.get("limit") or (ceiling if over_time else DEFAULT_LIMIT))
    except (TypeError, ValueError) as exc:
        raise ValidationError("limit must be a number.") from exc
    return max(1, min(limit, ceiling))


def _totals(session, statement, measures: list[Measure]) -> dict[str, Any]:
    """Every measure over the whole selection, unGROUPed.

    Computed separately rather than summed from the rows, because an average of
    averages is not an average and a collapsed tail would be missing from it.
    """
    subquery = statement.subquery()
    columns = [_over(subquery, measure).label(measure.key) for measure in measures]
    # `select_from` explicitly: `select(func.count())` carries no FROM of its
    # own, and without this it counts one row rather than the selection's.
    row = session.execute(select(*columns).select_from(subquery)).one()
    return {measure.key: _number(value) for measure, value in zip(measures, row, strict=True)}


def _over(subquery, measure: Measure):
    """A measure applied to a subquery's column rather than the mapped one."""
    if measure.aggregation == "count":
        return func.count()
    column = subquery.c[measure.field.name]  # type: ignore[union-attr]
    return getattr(func, measure.aggregation)(cast(column, Numeric))


def _number(value: Any) -> Any:
    if value is None:
        return 0
    try:
        number = float(value)
    except (TypeError, ValueError):  # pragma: no cover - aggregates are numeric
        return 0
    return int(number) if number.is_integer() else round(number, 2)
