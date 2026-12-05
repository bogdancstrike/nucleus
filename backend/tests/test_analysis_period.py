"""Grouped analysis (§2, §28, §44, §71): analysis period."""

from __future__ import annotations

import pytest

from tests.analysis_support import PREFIX, RUN, _authenticate  # noqa: F401


def test_analysis_needs_a_bearer_token(client):
    assert client.post(RUN, json={"resource_type": "order"}).status_code == 401
    assert client.get(f"{PREFIX}/api/analysis/catalog").status_code == 401


def test_a_period_name_resolves_to_one_window():
    from src.services.analytics.analysis import period_window

    # Resolved on the server so a tile, the chart beneath it and the list it
    # drills into cannot each decide what "last 30 days" means (§44).
    window = period_window("last_30_days")
    assert window.start is not None and window.end is not None
    assert 29 <= (window.end - window.start).days <= 30
    assert period_window("all_time").start is None


def test_an_unknown_period_is_refused_with_the_ones_that_exist():
    from src.core.http.errors import ValidationError
    from src.services.analytics.analysis import period_window

    with pytest.raises(ValidationError) as raised:
        period_window("since_tuesday")
    assert "last_30_days" in raised.value.details["allowed"]


@pytest.mark.database
def test_the_catalogue_offers_only_what_the_declaration_publishes(client, monkeypatch):
    from src.services.records.explorer import resources

    body = client.get(
        f"{PREFIX}/api/analysis/catalog", headers=_authenticate(monkeypatch)
    ).get_json()

    orders = next(item for item in body["datasets"] if item["key"] == "order")
    declared = resources()["order"].fields
    # Every dimension and measure is a declared field, so the builder cannot
    # offer a column the compiler will reject.
    assert {item["name"] for item in orders["dimensions"]} <= set(declared.by_name)
    assert {item["name"] for item in orders["measures"]} <= set(declared.by_name)
    # And only numbers can be measured.
    assert all(declared.by_name[item["name"]].kind == "number" for item in orders["measures"])
    # The date a period means for orders is when they were placed, not when
    # somebody last edited them.
    assert orders["default_date"] == "placed_at"


@pytest.mark.database
def test_it_groups_and_measures_in_sql_rather_than_over_a_page(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = client.post(
        RUN,
        json={
            "resource_type": "order",
            "dimensions": ["status"],
            "measures": [{"aggregation": "sum", "field": "total"}, {"aggregation": "count"}],
        },
        headers=headers,
    ).get_json()

    # Measured against what one page of the list actually returns rather than
    # against a constant: the seed ships at two scales, and a test that only
    # holds on the larger one is a test that fails for the reason it was never
    # about (§57).
    page = client.post(
        f"{PREFIX}/api/explorer/query",
        json={"resource_type": "order", "page_size": 10},
        headers=headers,
    ).get_json()
    assert body["matched"] == page["total"] > page["page_size"]
    # The parts reconcile with the whole: the rows plus the collapsed tail add
    # up to the total the server computed separately.
    drawn = sum(row["values"]["count"] for row in body["rows"])
    tail = (body["other"] or {}).get("values", {}).get("count", 0) or 0
    assert drawn + tail == body["totals"]["count"] == body["matched"]


@pytest.mark.database
def test_a_date_dimension_is_bucketed_and_reads_in_order(client, monkeypatch):
    body = client.post(
        RUN,
        json={
            "resource_type": "order",
            "dimensions": [{"field": "placed_at", "granularity": "month"}],
            "measures": [{"aggregation": "sum", "field": "total"}],
            "period": "last_365_days",
        },
        headers=_authenticate(monkeypatch),
    ).get_json()

    buckets = [row["keys"][0] for row in body["rows"]]
    assert buckets == sorted(buckets)
    # A time series is not a top-N: its tail is not folded into "Other",
    # because the missing rows would be a hole in the line.
    assert body["other"] is None
    assert body["dimensions"][0]["granularity"] == "month"


@pytest.mark.database
def test_a_period_narrows_the_rows_it_measures(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    payload = {"resource_type": "order", "measures": [{"aggregation": "count"}]}

    everything = client.post(RUN, json=payload, headers=headers).get_json()
    recent = client.post(
        RUN, json={**payload, "period": "last_30_days"}, headers=headers
    ).get_json()

    assert recent["matched"] < everything["matched"]
    assert recent["period"]["field"] == "placed_at"
