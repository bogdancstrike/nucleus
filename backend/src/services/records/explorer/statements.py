"""Turning a plan into a SQL statement."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select

from src.core.utils.pagination import parse_page
from src.core.data.query import apply_filters, apply_sort
from src.core.data.rules import compile_tree
from src.services.records.explorer.querying import _base_statement
from src.services.records.explorer.registry import resource_for
from src.services.records.explorer.plans import Plan, _plan


def statement_of(plan: Plan) -> Select:
    """The rows a plan asks for, unpaged.

    Shared by the streamed download and the background job so the two cannot
    drift: an export that queued because it was large must be the same question
    as the one that would have streamed had it been small.
    """
    resource = plan.resource
    args = dict(plan.filters)
    if plan.query_text:
        args["q"] = plan.query_text

    statement = apply_filters(_base_statement(resource), args, resource.fields)
    predicate = compile_tree(plan.condition_tree, resource.fields)
    if predicate is not None:
        statement = statement.where(predicate)
    page = parse_page({"sort": plan.sort, "order": plan.order}, default_sort=resource.default_sort)
    return apply_sort(statement, page, resource.fields, default=resource.default_sort)


def statement_for(payload: dict[str, Any], *, principal) -> Select:
    """The rows a question names, unpaged, for a caller that is not exporting.

    The same query the list ran, reached through the same validation — which is
    what makes "everything matching this filter" (§43) mean exactly what the
    reader was looking at. A second filter implementation for bulk is a second
    place for "case-insensitive" to be decided differently, and the first time
    the two disagreed somebody would have changed rows they never saw.

    Authorised as a *read*, because naming rows is reading them; whether the
    caller may then write to them is the bulk service's question.

    It goes through `Plan`, which also carries a format and a column list that
    a selection has no use for; both default harmlessly. Building the statement
    a second way to avoid two unused fields would be trading a cosmetic
    duplication for the one that matters.
    """
    resource_for(payload.get("resource_type"), principal=principal)
    return statement_of(_plan(payload))
