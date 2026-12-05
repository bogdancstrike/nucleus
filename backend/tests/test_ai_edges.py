"""AI edges: brief sources the reader cannot see, references named loosely, tools that refuse."""

from __future__ import annotations

from types import SimpleNamespace
from uuid import uuid4

import pytest

from src.core.data.db import session_scope
from src.core.http.errors import ApiError, ValidationError
from src.services.ai.brief import work_sources
from src.services.ai.filters.references import _references
from src.services.ai.tools import execution
from src.services.records import explorer
from tests.patching import patch_package
from tests.personas import principal


def test_brief_sources_stay_quiet_for_a_reader_without_the_permission():
    blind = SimpleNamespace(principal=SimpleNamespace(can=lambda permission: False))
    for source in (work_sources.sla, work_sources.tasks, work_sources.invitations):
        assert source(blind) is None


def test_brief_sources_skip_a_feed_or_calendar_that_refuses(monkeypatch):
    from datetime import datetime, timezone

    from src.services.collaboration import announcements
    from src.services.work import calendar

    def refuse(*_a, **_k):
        raise ApiError("not today")

    patch_package(monkeypatch, announcements, "feed", refuse)
    patch_package(monkeypatch, calendar, "window", refuse)
    brief = SimpleNamespace(session=None, principal=SimpleNamespace(can=lambda permission: True),
                            moment=datetime(2026, 6, 1, tzinfo=timezone.utc), items=[])
    assert work_sources.acknowledgements(brief) is None
    assert work_sources.invitations(brief) is None


def _customer_field():
    return next(spec for spec in explorer.resources()["ticket"].fields.by_name.values()
                if explorer.references_of(spec) == "customer")


def test_a_named_reference_without_a_session_is_skipped():
    assert _references(None, _customer_field(), ["Acme"], principal=SimpleNamespace(user_id=None)) == []


@pytest.mark.database
def test_a_name_that_matches_nothing_exactly_is_searched_as_part_of_a_name(app):
    admin = principal(app, "admin")
    with session_scope() as session:
        assert _references(session, _customer_field(), ["zz-no-customer-zz"], principal=admin) == []


@pytest.mark.database
def test_tools_refuse_an_unknown_metric_and_collections_the_reader_cannot_see(app):
    admin = principal(app, "admin")
    with session_scope() as session:
        with pytest.raises(ValidationError, match="metric must be"):
            execution.count_records(session, {
                "dataset": "order", "metric": "median", "metric_field": "total",
            }, principal=admin)
        with pytest.raises(ValidationError, match="None of the chosen collections"):
            execution.search_documents(session, {"query": "renewal"}, principal=admin,
                                       sources={"collections": [str(uuid4())]})
        answer, cites = execution.global_search(session, {"text": "TSK"}, principal=admin)
        assert answer["groups"] and cites
