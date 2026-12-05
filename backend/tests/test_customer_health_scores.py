"""Customer health (§12): a weighted model from tickets, orders and usage, with trend: customer health scores."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.services.records import customer_health as service
from tests.customer_health_support import BASE, TODAY, _auth  # noqa: F401


def test_a_quiet_happy_account_scores_high_and_explains_itself():
    inputs = service.Inputs(
        orders_recent=6, orders_previous=4, value_recent=12000, value_previous=8000,
        last_order_at=TODAY - timedelta(days=5), devices=4, devices_online=4,
        last_contact_at=TODAY - timedelta(days=3),
        contract={"reference": "CTR-1", "stage": "COMMITTED", "probability": 90, "days_to_end": 40},
    )
    result = service.score(inputs, service.DEFAULT_WEIGHTS, {}, today=TODAY)
    assert result["band"] == "HEALTHY"
    parts = result["components"]
    assert parts["tickets"]["score"] == 100
    assert parts["tickets"]["facts"][0]["text"] == "No open support tickets"
    assert parts["renewal"]["score"] == 100
    assert "committed to renew" in parts["renewal"]["facts"][0]["text"]
    # The contributions are the score.
    assert round(sum(p["contribution"] for p in parts.values())) == result["score"]
    assert {p["share"] for p in parts.values()} == {30.0, 25.0, 15.0}


def test_problems_take_points_off_and_name_themselves():
    inputs = service.Inputs(open_tickets=3, escalated=2, breached=1, last_order_at=None,
                            last_contact_at=None, contract={"reference": "CTR-9", "stage": "CHURNED",
                                                            "probability": 0, "days_to_end": -5})
    result = service.score(inputs, service.DEFAULT_WEIGHTS, {}, today=TODAY)
    parts = result["components"]
    assert parts["tickets"]["score"] == 100 - 3 * 5 - 2 * 15 - 12
    texts = [fact["text"] for fact in parts["tickets"]["facts"]]
    assert texts == ["3 open tickets", "2 escalated tickets", "1 SLA breach in 90 days"]
    assert parts["orders"]["facts"][0]["text"] == "No orders yet"
    assert parts["usage"]["facts"][0]["text"] == "No devices under management"
    assert parts["usage"]["facts"][1]["text"] == "Never contacted"
    assert parts["renewal"]["score"] == 0
    assert result["band"] == "CRITICAL"


def test_renewal_weighs_proximity_and_probability():
    near = service.Inputs(contract={"reference": "C", "stage": "NEGOTIATION", "probability": 50, "days_to_end": 12})
    far = service.Inputs(contract={"reference": "C", "stage": "UPCOMING", "probability": 50, "days_to_end": 400})
    ended = service.Inputs(contract={"reference": "C", "stage": "UPCOMING", "probability": 50, "days_to_end": -3})
    none = service.Inputs()
    score = lambda i: service.score(i, service.DEFAULT_WEIGHTS, {}, today=TODAY)["components"]["renewal"]  # noqa: E731
    assert score(far)["score"] > score(near)["score"]
    assert "ends in 12 days" in score(near)["facts"][0]["text"]
    assert "ended 3 days ago" in score(ended)["facts"][0]["text"]
    assert score(none)["score"] == 70
    assert score(none)["facts"][0]["text"] == "No contract on file"


def test_usage_reads_devices_and_contact():
    online = service.Inputs(devices=10, devices_online=8, device_errors=3, last_contact_at=TODAY - timedelta(days=1))
    parts = service.score(online, service.DEFAULT_WEIGHTS, {}, today=TODAY)["components"]["usage"]
    texts = [f["text"] for f in parts["facts"]]
    assert texts[0] == "8 of 10 devices online"
    assert "3 device errors reported" in texts
    assert texts[-1] == "Last contact 1 day ago"


@pytest.mark.parametrize("recent,previous,expected", [(0, 0, 30.0), (5, 0, 100.0), (10, 5, 100.0), (5, 10, 25.0), (0, 4, 0.0)])
def test_trend_is_fifty_when_flat(recent, previous, expected):
    assert service._trend(recent, previous) == expected
    assert service._trend(4, 4) == 50.0


def test_bands_follow_the_cut_offs():
    thresholds = {"bands": {"healthy": 80, "at_risk": 50}}
    assert service.band_for(80, thresholds) == "HEALTHY"
    assert service.band_for(79, thresholds) == "AT_RISK"
    assert service.band_for(49, thresholds) == "CRITICAL"


def test_weights_are_normalised_and_zero_weights_ignored():
    inputs = service.Inputs(open_tickets=20)
    only_tickets = service.score(inputs, {"tickets": 10, "orders": 0, "usage": 0, "renewal": 0}, {}, today=TODAY)
    assert only_tickets["score"] == 0
    assert only_tickets["components"]["orders"]["contribution"] == 0


def test_merged_thresholds_ignore_unknown_keys():
    merged = service._merged(service.DEFAULT_THRESHOLDS, {"bands": {"healthy": 90, "bogus": 1}, "nope": {}})
    assert merged["bands"] == {"healthy": 90, "at_risk": 40}
    assert "nope" not in merged


@pytest.mark.database
def test_health_needs_a_token(client):
    assert client.get(BASE).status_code == 401


@pytest.mark.database
def test_the_portfolio_has_a_distribution_movers_and_a_list(client, monkeypatch):
    headers = _auth(monkeypatch)
    body = client.get(f"{BASE}?page_size=5&sort=score&order=asc", headers=headers).get_json()
    assert body["total"] > 0
    assert sum(item["count"] for item in body["distribution"]) == body["total"]
    assert sum(item["count"] for item in body["histogram"]) == body["total"]
    assert len(body["items"]) <= 5
    scores = [item["score"] for item in body["items"]]
    assert scores == sorted(scores)
    assert set(body["movers"]) == {"period", "up", "down"}
    assert body["can_configure"] is True

    critical = client.get(f"{BASE}?band=critical&period=7d&sort=delta&order=desc", headers=headers).get_json()
    assert all(item["band"] == "CRITICAL" for item in critical["items"])
    assert critical["movers"]["period"] == "7d"
    named = client.get(f"{BASE}?q=zzzz-no-such-customer", headers=headers).get_json()
    assert named["matching"] == 0
    for key in ("name", "value"):
        assert client.get(f"{BASE}?sort={key}", headers=headers).status_code == 200
    assert client.get(f"{BASE}?page=x", headers=headers).status_code == 400
