"""Insights (§43): a question, a page composed from the registry, data bound as the viewer: insights suggestions and validation."""

from __future__ import annotations

import pytest

from src.services.analytics.insights import spec as specs
from tests.insights_support import API, SPEC, _as, fake_ai  # noqa: F401


@pytest.mark.database
def test_suggestions_save_pin_share_refresh_and_remove(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    listing = client.get(API, headers=headers).get_json()
    keys = [s["key"] for s in listing["suggestions"]]
    assert "order-1" in keys and listing["datasets"]
    draft = client.post(f"{API}/suggestions/order-1", headers=headers).get_json()
    assert draft["source"] == "suggested" and draft["title"] == "Sales this year"
    revenue = draft["rendered"]["blocks"][0]
    assert "delta" in revenue["data"] or "previous" in revenue["data"]
    assert client.post(f"{API}/suggestions/order-99", headers=headers).status_code == 404

    saved = client.post(API, json={**draft, "scope": "PUBLIC"}, headers=headers)
    assert saved.status_code == 201, saved.get_json()
    insight = saved.get_json()
    assert insight["id"] and insight["scope"] == "PUBLIC" and insight["datasets"] == ["order"]
    assert insight["rendered"]["blocks"][3]["data"]["categories"]

    pinned = client.put(f"{API}/{insight['id']}", json={"pinned": True, "title": "Sales"}, headers=headers).get_json()
    assert pinned["pinned"] is True and pinned["title"] == "Sales" and pinned["spec"]["title"] == "Sales"
    first = client.get(API, headers=headers).get_json()["items"][0]
    assert first["id"] == insight["id"]

    refreshed = client.post(f"{API}/{insight['id']}/refresh", headers=headers).get_json()
    assert refreshed["refreshed_at"] >= insight["refreshed_at"]
    fresh = client.get(f"{API}/{insight['id']}?fresh=true", headers=headers).get_json()
    assert fresh["rendered"]["blocks"][0]["data"]

    # Somebody else sees a public insight with *their* numbers, and cannot change it.
    other = _as(monkeypatch, "analyst", "analyst")
    assert insight["id"] in [i["id"] for i in client.get(API, headers=other).get_json()["items"]]
    theirs = client.post(f"{API}/{insight['id']}/refresh", headers=other).get_json()
    assert theirs["rendered"]["blocks"][0]["data"]
    assert client.put(f"{API}/{insight['id']}", json={"title": "x"}, headers=other).status_code == 403
    assert client.delete(f"{API}/{insight['id']}", headers=other).status_code == 403

    headers = _as(monkeypatch)
    private = client.put(f"{API}/{insight['id']}", json={"scope": "SHARED", "member_ids": []}, headers=headers)
    assert private.get_json()["scope"] == "SHARED"
    other = _as(monkeypatch, "analyst", "analyst")
    assert client.get(f"{API}/{insight['id']}", headers=other).status_code == 404

    headers = _as(monkeypatch)
    mine = client.get(f"{API}?scope=mine&q=Sales", headers=headers).get_json()
    assert insight["id"] in [i["id"] for i in mine["items"]]
    assert client.delete(f"{API}/{insight['id']}", headers=headers).get_json()["deleted"] is True
    assert client.get(f"{API}/{insight['id']}", headers=headers).status_code == 404


@pytest.mark.database
def test_a_query_the_viewer_may_not_run_is_that_component_s_error(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    spec = {"title": "Mixed", "blocks": [
        {"type": "kpi", "label": "Bad field", "query": {"dataset": "order", "measures": [{"aggregation": "sum", "field": "nope"}]}},
        {"type": "table", "title": "Unknown dataset", "records": {"dataset": "spaceships"}},
        {"type": "callout", "tone": "warning", "title": "Note", "text": "Kept."},
    ]}
    saved = client.post(API, json={"question": "q", "spec": spec}, headers=headers).get_json()
    blocks = saved["rendered"]["blocks"]
    assert blocks[0]["error"] and blocks[1]["error"] and "error" not in blocks[2]
    assert len(saved["warnings"]) == 2


@pytest.mark.database
def test_validation(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    assert client.post(f"{API}/generate", json={"question": ""}, headers=headers).status_code == 400
    assert client.post(f"{API}/generate", json={"question": "x" * 600}, headers=headers).status_code == 400
    assert client.post(API, json={"question": "", "spec": SPEC}, headers=headers).status_code == 400
    assert client.post(API, json={"question": "q", "spec": {"blocks": []}}, headers=headers).status_code == 400
    saved = client.post(API, json={"question": "q", "spec": SPEC}, headers=headers).get_json()
    assert client.put(f"{API}/{saved['id']}", json={"title": " "}, headers=headers).status_code == 400


def test_validation_keeps_only_what_the_registry_knows():
    spec, warnings = specs.validate({
        "title": "T" * 300,
        "blocks": [
            {"type": "KPI", "label": "Value", "value": 42, "format": "currency", "width": "half", "evil": "<script>"},
            {"type": "kpi", "label": "Nothing"},
            {"type": "markdown", "text": ""},
            "not a node",
            {"type": "section", "title": "S", "blocks": [
                {"type": "callout", "tone": "loud", "text": "t"},
                {"type": "section", "blocks": [{"type": "markdown", "text": "deep"}]},
            ]},
            {"type": "comparison", "title": "C", "items": [{"label": "A", "value": 1}, "x"]},
            {"type": "timeline", "title": "T", "events": [{"date": "2026-01-01", "title": "Start", "tone": "nope"}]},
            {"type": "list", "title": "L", "items": [{"title": "One", "value": True}]},
            {"type": "progress", "label": "P", "value": 3, "max": 10},
            {"type": "line", "query": {"dataset": "order", "dimensions": "placed_at", "measures": "count",
                                       "limit": 999, "filters": {"status": "DELIVERED"}, "period": "last_30_days"}},
            {"type": "table", "records": {"dataset": "order", "columns": ["reference"], "limit": 500, "order": "asc"}},
        ],
    })
    assert len(spec["title"]) == 200
    kpi = spec["blocks"][0]
    assert kpi == {"type": "kpi", "width": "half", "label": "Value", "value": 42, "format": "currency"}
    section = spec["blocks"][1]
    assert section["blocks"][0]["tone"] == "info" and len(section["blocks"]) == 1
    assert spec["blocks"][2]["data"]["items"] == [{"label": "A", "value": 1}]
    assert spec["blocks"][3]["data"]["events"][0]["tone"] is None
    assert spec["blocks"][4]["data"]["items"][0]["value"] is None
    line = spec["blocks"][6]["query"]
    assert line["dimensions"] == ["placed_at"] and line["limit"] == 50
    assert spec["blocks"][7]["records"]["limit"] == 20 and spec["blocks"][7]["records"]["order"] == "asc"
    assert any("no data" in w for w in warnings) and any("do not nest" in w for w in warnings)
    assert any("not a component" in w for w in warnings)
    assert specs.queries_of(spec) == ["order"]
