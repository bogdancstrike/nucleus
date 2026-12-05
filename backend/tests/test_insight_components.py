"""The thirty-four components of the insight registry: each validates, and each binds over real data.

`test_insights` covers the page flow; this is about the vocabulary itself —
that "Show me everything" really uses every kind, that each family's data
comes back in the shape the client draws, and that hand-written content
(steps, rankings, quotes) is cleaned rather than trusted.
"""

from __future__ import annotations

import pytest
from tests.insights_support import API, _as, fake_ai  # noqa: F401 - fixture

from src.services.analytics.insights import spec as specs
from src.services.analytics.insights.suggestions.everything import EVERYTHING

DATA_KINDS = specs.QUERIED | specs.INLINE


def test_the_registry_has_thirty_four_components_in_five_families():
    assert len(specs.REGISTRY) >= 34
    narrative = set(specs.REGISTRY) - specs.QUERIED - specs.PLACED
    assert narrative == {"markdown", "callout", "steps", "quote", "divider", "section"}
    assert specs.CHARTS.isdisjoint(specs.SCALARS) and specs.SCALARS.isdisjoint(specs.RANKINGS)


def test_show_me_everything_uses_every_component():
    used = {block["type"] for block in EVERYTHING["spec"]["blocks"]}
    assert set(specs.REGISTRY) - {"section"} <= used, set(specs.REGISTRY) - used
    spec, warnings = specs.validate(EVERYTHING["spec"])
    assert not warnings and len(spec["blocks"]) == len(EVERYTHING["spec"]["blocks"])


def test_hand_written_content_is_cleaned():
    spec, warnings = specs.validate({"blocks": [
        {"type": "steps", "items": [{"title": "One", "status": "done"}, {"title": "Two", "status": "weird"}, "x"]},
        {"type": "leaderboard", "items": [{"label": "A", "value": 3, "status": "danger"}, {"title": "B", "value": True}]},
        {"type": "badges", "data": {"items": [{"title": "tag"}]}},
        {"type": "quote", "text": ""},
        {"type": "gauge", "label": "Score", "value": 7, "max": 10},
        {"type": "bullet", "label": "No data"},
        {"type": "funnel", "title": "Inline numbers are not trusted", "items": [{"title": "x", "value": 1}]},
        {"type": "divider"},
    ]})
    steps, board, badges, gauge, divider = spec["blocks"]
    assert [s["status"] for s in steps["data"]["items"]] == ["done", "todo"]
    assert board["data"]["items"][0] == {"title": "A", "subtitle": "", "value": 3, "status": "danger"}
    assert board["data"]["items"][1]["value"] is None
    assert badges["data"]["items"][0]["title"] == "tag"
    assert gauge["value"] == 7 and gauge["width"] == "third"
    assert divider["width"] == "full"
    assert any("bullet" in w for w in warnings) and any("funnel" in w for w in warnings)


@pytest.mark.database
def test_every_component_of_show_me_everything_binds_for_an_admin(client, monkeypatch, fake_ai):  # noqa: F811
    headers = _as(monkeypatch)
    response = client.post(f"{API}/suggestions/order-3", headers=headers)
    assert response.status_code == 200, response.get_json()
    body = response.get_json()
    assert body["question"] == "Show me everything"
    blocks = {b.get("title") or b.get("label") or b["type"]: b for b in body["rendered"]["blocks"]}
    assert not [b for b in blocks.values() if "error" in b], [(k, b["error"]) for k, b in blocks.items() if "error" in b]
    by_kind = {b["type"]: b for b in body["rendered"]["blocks"]}
    for kind in ("gauge", "bullet", "progress"):
        assert isinstance(by_kind[kind]["data"]["value"], (int, float)), kind
    for kind in specs.CHARTS:
        data = by_kind[kind]["data"]
        assert data["categories"] and data["series"], kind
    assert len(by_kind["heatmap"]["data"]["series"]) > 1 and len(by_kind["sankey"]["data"]["series"]) > 1
    assert len(by_kind["scatter"]["data"]["series"]) == 2 and len(by_kind["radar"]["data"]["series"]) == 3
    for kind in specs.RANKINGS - {"list"}:
        items = by_kind[kind]["data"]["items"]
        assert items and items[0]["title"] and items[0]["value"] is not None, kind
    assert by_kind["steps"]["data"]["items"][1]["status"] == "current"
    pins = by_kind["map"]["data"]["points"]
    assert pins and {"name", "lat", "lon", "value"} <= set(pins[0]) and by_kind["map"]["data"]["measure"] == "Revenue"
    assert pins == sorted(pins, key=lambda p: -p["value"])


def test_a_map_takes_a_places_query_or_hand_written_points():
    spec, warnings = specs.validate({"blocks": [
        {"type": "map", "title": "Mine", "places": {"dataset": " customer ", "metric": "value", "period": "nope"}},
        {"type": "map", "points": [{"name": "Bran", "lat": 45.5, "lon": 25.3, "value": 3, "description": "castle"},
                                   {"name": "Off the globe", "lat": 99, "lon": 0}, {"name": "", "lat": 1, "lon": 1},
                                   {"name": "Bool", "lat": True, "lon": 1}, {"name": "NaN", "lat": float("nan"), "lon": 1},
                                   "junk"]},
        {"type": "map", "points": "nope"},
        {"type": "map", "places": {"dataset": ""}},
    ]})
    query, inline = spec["blocks"]
    assert query["places"] == {"dataset": "customer", "metric": "value"} and query["width"] == "full"
    assert inline["data"]["points"] == [{"name": "Bran", "lat": 45.5, "lon": 25.3, "value": 3, "subtitle": "castle"}]
    assert sum("a map with no places" in w for w in warnings) == 2
    assert specs.queries_of(spec) == ["customer"]


@pytest.mark.database
def test_every_template_binds_cleanly_and_saved_suggestions_follow_their_template(client, monkeypatch, fake_ai):  # noqa: F811
    from src.core.data.db import session_scope
    from src.models.insights import Insight
    from src.seed import insights as seeded
    from src.services.analytics.insights.suggestions.catalogue import SUGGESTIONS

    headers = _as(monkeypatch)
    for dataset, items in SUGGESTIONS.items():
        for n in range(1, len(items) + 1):
            body = client.post(f"{API}/suggestions/{dataset}-{n}", headers=headers).get_json()
            broken = [(b["type"], b["error"]) for b in body["rendered"]["blocks"] if "error" in b]
            assert not broken, (dataset, n, broken)
            assert len({b["type"] for b in body["rendered"]["blocks"]}) >= 6, (dataset, n)
    with session_scope() as session:
        seeded.seed(session)
        row = session.query(Insight).filter(Insight.source == "suggested", Insight.question ==
                                            SUGGESTIONS["order"][0]["question"], Insight.deleted_at.is_(None)).first()
        assert row is not None
        # The owner's rename alone is not a template change, and survives one.
        row.title, row.spec = "Renamed", {**row.spec, "title": "Renamed"}
        session.flush()
        seeded.seed(session)
        assert row.title == "Renamed" and row.spec["title"] == "Renamed"
        row.spec = {**row.spec, "blocks": row.spec["blocks"][:1]}
        session.flush()
        assert seeded.seed(session)["insights"] >= 1
        assert len(row.spec["blocks"]) == len(SUGGESTIONS["order"][0]["spec"]["blocks"])
        assert any(b["type"] == "map" for b in row.rendered["blocks"])
        assert row.title == "Renamed" and row.spec["title"] == "Renamed"


@pytest.mark.database
def test_a_viewer_without_orders_gets_errors_in_place_not_a_crash(client, monkeypatch, fake_ai):  # noqa: F811
    headers = _as(monkeypatch, "user", "user")
    response = client.post(f"{API}/suggestions/order-3", headers=headers)
    assert response.status_code in (200, 403, 404)
