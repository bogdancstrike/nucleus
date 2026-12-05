"""`core/data/query.py`: query parameter layer facets."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.query import apply_filters, count_of, facets_for
from tests.query_support import probe, spec  # noqa: F401


@pytest.mark.database
def test_the_count_ignores_the_page_and_the_facets_follow_the_filters(engine, probe, spec):
    statement = apply_filters(select(probe.c.id), {"name": "pop"}, spec)
    with engine.connect() as connection:
        from sqlalchemy.orm import Session

        session = Session(bind=connection)
        # The total is over the *question*, not the page it drew: a footer
        # reading "1–25 of 25" for a filtered set of four thousand is the
        # defect this exists to prevent.
        assert count_of(session, statement.limit(1)) == 2
        facets = facets_for(session, statement, spec)

    # Reachable from where the reader already is, rather than every value in
    # the table — BLOCKED is not offered because no row named "pop" has it.
    # Ordered by count, and ties are the database's business — so the *set*
    # is what this asserts.
    assert sorted(facets["status"], key=lambda one: one["value"]) == [
        {"value": "CLOSED", "count": 1},
        {"value": "OPEN", "count": 1},
    ]
