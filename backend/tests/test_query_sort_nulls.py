"""`apply_sort` keeps NULLs out of the way only where a column can hold them."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from src.core.utils.pagination import parse_page
from src.core.data.query import Field, FieldSet
from src.core.data.query.statements import apply_sort


def _sql(sort: str, order: str = "desc") -> str:
    from src.models.platform import SystemLog

    spec = FieldSet(
        Field("logged_at", SystemLog.logged_at, kind="datetime"),
        Field("logger", SystemLog.logger),
        Field("id", SystemLog.id, kind="uuid"),
    )
    page = parse_page({"sort": sort, "order": order}, default_sort="logged_at")
    statement = apply_sort(select(SystemLog), page, spec, default="logged_at")
    return str(statement.compile(dialect=postgresql.dialect()))


def test_a_not_null_column_sorts_without_a_nulls_clause_so_an_index_can_serve_it():
    sql = _sql("logged_at")
    assert "logged_at DESC" in sql and "NULLS" not in sql.split("ORDER BY")[1].split(",")[0]


def test_a_nullable_column_still_puts_nulls_last():
    assert "logger DESC NULLS LAST" in _sql("logger")
    assert "logger ASC NULLS FIRST" in _sql("logger", "asc")


def test_facets_over_the_newest_rows_count_only_that_window():
    """`facets_for(newest=...)` groups a bounded, newest-first subquery."""
    from unittest.mock import MagicMock

    from src.core.data.query.aggregates import facets_for
    from src.models.platform import SystemLog

    spec = FieldSet(Field("level", SystemLog.level, kind="enum", facet=True))
    session = MagicMock()
    session.execute.return_value.all.return_value = [("INFO", 3), (None, 1)]
    out = facets_for(session, select(SystemLog), spec, newest=(SystemLog.logged_at, 10))
    assert out == {"level": [{"value": "INFO", "count": 3}]}
    sql = str(session.execute.call_args[0][0].compile(dialect=postgresql.dialect()))
    assert "ORDER BY system_logs.logged_at DESC" in sql and "LIMIT" in sql
