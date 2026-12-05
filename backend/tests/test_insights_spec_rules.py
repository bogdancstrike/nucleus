"""Insights (§43): a question, a page composed from the registry, data bound as the viewer: insights spec rules."""

from __future__ import annotations

import pytest

from src.services.analytics.insights import spec as specs
from src.services.analytics.insights import suggestions as suggestions
from tests.insights_support import API, _as, fake_ai  # noqa: F401


def test_a_spec_with_nothing_usable_is_refused():
    with pytest.raises(specs.SpecError):
        specs.validate("nope")
    with pytest.raises(specs.SpecError):
        specs.validate({"blocks": [{"type": "nope"}]})


def test_too_many_components_are_cut():
    spec, warnings = specs.validate({"blocks": [{"type": "markdown", "text": str(i)} for i in range(specs.MAX_NODES + 5)]})
    assert len(spec["blocks"]) == specs.MAX_NODES and warnings


def test_every_suggestion_is_a_valid_spec():
    for dataset, items in suggestions.SUGGESTIONS.items():
        for item in items:
            spec, warnings = specs.validate(item["spec"])
            assert not warnings, (dataset, warnings)
            assert set(specs.queries_of(spec)) == {dataset}
    assert suggestions.find("order-x") is None and suggestions.find("nothing") is None


@pytest.mark.database
def test_every_component_binds_its_query(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    spec = {"title": "All of them", "blocks": [
        {"type": "progress", "label": "Delivered", "max": 1000,
         "query": {"dataset": "order", "measures": ["count"], "filters": {"status": "DELIVERED"}}},
        {"type": "comparison", "title": "By channel", "query": {"dataset": "order", "dimensions": ["channel"]}},
        {"type": "list", "title": "Top channels", "query": {"dataset": "order", "dimensions": ["channel"]}},
        {"type": "timeline", "title": "Per month", "query": {"dataset": "order",
                                                             "dimensions": [{"field": "placed_at", "granularity": "month"}],
                                                             "period": "last_180_days"}},
        {"type": "timeline", "title": "Latest", "records": {"dataset": "order", "sort": "placed_at",
                                                            "date_field": "placed_at", "limit": 3}},
        {"type": "list", "title": "Customers", "records": {"dataset": "customer", "limit": 3}},
        {"type": "table", "title": "Grouped", "query": {"dataset": "order", "dimensions": ["status"],
                                                       "measures": ["count", {"aggregation": "sum", "field": "total"}]}},
        {"type": "bar", "title": "Two dimensions", "query": {"dataset": "order", "dimensions": ["channel", "status"]}},
        {"type": "pie", "title": "Long tail", "query": {"dataset": "customer", "dimensions": ["city"], "limit": 3}},
    ]}
    saved = client.post(API, json={"question": "everything", "spec": spec}, headers=headers).get_json()
    blocks = saved["rendered"]["blocks"]
    assert not [b for b in blocks if "error" in b], [b.get("error") for b in blocks]
    progress, comparison, top, months, latest, customers, grouped, stacked, tail = (b["data"] for b in blocks)
    assert isinstance(progress["value"], int)
    assert comparison["items"] and top["items"][0]["title"]
    assert months["events"] and latest["events"][0]["href"].startswith("/orders/")
    assert customers["items"][0]["href"].startswith("/customers/")
    assert [c["label"] for c in grouped["columns"]][0] == "Status" and grouped["rows"]
    assert len(stacked["series"]) > 1
    assert tail["categories"][-1] == "Other"
