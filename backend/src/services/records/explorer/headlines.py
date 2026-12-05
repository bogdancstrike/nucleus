"""Headline numbers, breakdowns and trends for a dataset (§44, §71)."""

from __future__ import annotations

from typing import Any

from src.core.data import cache
from src.core.http.errors import ValidationError
from src.services.records.explorer.registry import resource_for
from src.services.records.explorer.headline_metrics import _insights


def insights(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """What a dataset says about the rows the reader is currently looking at.

    Deliberately the *same* filters as the list beside it. A summary computed
    over the whole table while the table below shows a filtered slice is two
    answers to one question, and the reader has no way to tell which is which —
    so this takes the identical payload `run` takes and applies it identically.

    Everything is aggregated in PostgreSQL. Summing a page of twenty-five rows
    in the browser gives "revenue: 41 000" for a dataset holding four million,
    which is not a smaller version of the right answer but a wrong one.

    What is returned is decided by the `Insight` declared on the resource, so
    adding a headline number to a dataset is a declaration rather than an
    endpoint and a page.
    """
    if not isinstance(payload, dict):
        raise ValidationError("The query must be a JSON object.")
    resource = resource_for(payload.get("resource_type"), principal=principal)

    # Cached on the question *and* on the dataset's generation, because this is
    # a `COUNT`, a `SUM`, up to eight `GROUP BY`s and a thirty-bucket trend
    # over the whole filtered set — every one of which the list beside it asks
    # again on each page, sort and filter change. Invalidated by the writes
    # that make it stale: a reader who has just closed a ticket must not be
    # shown their own change missing from the number above the table.
    #
    # Validated first and cached second. A bad payload has to be a bad request
    # rather than a cache key.
    # Not keyed on who is asking, and that is a claim about the query rather
    # than a convenience: `_base_statement` narrows by soft-deletion and
    # nothing else, so two readers who may see this dataset see the same
    # aggregate. Permission is checked above, on every request, and never from
    # the cache. **If a resource ever scopes rows by principal — by
    # organization, by assignment — that scope has to enter this key**, or one
    # reader's total will be served to another. Asserted in `test_explorer`.
    return cache.aggregate(
        f"insights:{resource.key}",
        _cacheable(payload),
        depends_on=(resource.key,),
        producer=lambda: _insights(session, payload, resource=resource),
    )


def _cacheable(payload: dict[str, Any]) -> dict[str, Any]:
    """Only the parts of a request that change the answer.

    `page` and `page_size` do not: the aggregates are over the whole filtered
    set, which is the property that makes them worth computing in SQL at all.
    Including them would give every page of a list its own cache entry and the
    cache would never be hit twice.
    """
    return {
        key: value
        for key, value in payload.items()
        if key not in ("page", "page_size", "sort", "order", "columns")
    }
