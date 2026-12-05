"""Customer health (§12): a weighted model from tickets, orders and usage, with trend: customer health detail."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.services.records import customer_health as service
from tests.customer_health_support import BASE, PREFIX, _auth, restore_model  # noqa: F401


@pytest.mark.database
def test_one_customer_has_a_score_a_breakdown_and_a_trend(client, monkeypatch):
    headers = _auth(monkeypatch)
    first = client.get(f"{BASE}?page_size=1", headers=headers).get_json()["items"][0]
    body = client.get(f"{BASE}/customers/{first['id']}?days=30", headers=headers).get_json()
    assert body["customer"]["id"] == first["id"]
    assert body["band"] in service.BANDS
    assert [c["key"] for c in body["components"]] == list(service.SIGNALS)
    assert all(point["day"] for point in body["trend"])
    assert set(body["thresholds"]) == {"healthy", "at_risk"}
    assert client.get(f"{BASE}/customers/{first['id']}?days=nope", headers=headers).status_code == 200
    assert client.get(f"{BASE}/customers/{uuid4()}", headers=headers).status_code == 404


@pytest.mark.database
def test_a_customer_without_a_score_is_scored_on_first_read(client, monkeypatch):
    headers = _auth(monkeypatch)
    made = client.post(f"{PREFIX}/api/records/customer", json={"name": "Health probe account"}, headers=headers)
    assert made.status_code == 201, made.get_json()
    body = client.get(f"{BASE}/customers/{made.get_json()['id']}", headers=headers).get_json()
    assert body["score"] >= 0
    assert body["components"][1]["facts"][0]["text"] == "No orders yet"


@pytest.mark.database
def test_the_model_is_read_by_anyone_and_changed_by_a_configurer(client, monkeypatch, restore_model):
    viewer = _auth(monkeypatch, "user", "viewer")
    model = client.get(f"{BASE}/model", headers=viewer).get_json()
    assert set(model["weights"]) == set(service.SIGNALS)
    assert model["can_configure"] is False
    refused = client.put(f"{BASE}/model", json={"weights": {"tickets": 50}}, headers=viewer)
    assert refused.status_code == 403

    admin = _auth(monkeypatch)
    saved = client.put(f"{BASE}/model", json={
        "name": "Support-heavy", "weights": {"tickets": 50, "orders": 20},
        "thresholds": {"bands": {"healthy": 72, "at_risk": 41}, "tickets": {"open": 4}},
    }, headers=admin)
    assert saved.status_code == 200, saved.get_json()
    body = saved.get_json()
    assert body["name"] == "Support-heavy"
    assert body["weights"]["tickets"] == 50
    assert body["thresholds"]["bands"] == {"healthy": 72, "at_risk": 41}
    assert body["recomputed"]["customers"] > 0


@pytest.mark.database
@pytest.mark.parametrize("payload,field", [
    ([], None),
    ({"weights": []}, "weights"),
    ({"weights": {"vibes": 3}}, "weights.vibes"),
    ({"weights": {"tickets": "x"}}, "weights.tickets"),
    ({"weights": {"tickets": 101}}, "weights.tickets"),
    ({"weights": {"tickets": 0, "orders": 0, "usage": 0, "renewal": 0}}, "weights"),
    ({"thresholds": []}, "thresholds"),
    ({"thresholds": {"moods": {}}}, "thresholds.moods"),
    ({"thresholds": {"bands": {"vibe": 3}}}, "thresholds.bands.vibe"),
    ({"thresholds": {"bands": {"healthy": 40, "at_risk": 60}}}, "thresholds.bands.at_risk"),
])
def test_a_bad_model_is_refused_with_the_field(client, monkeypatch, restore_model, payload, field):
    headers = _auth(monkeypatch)
    response = client.put(f"{BASE}/model", json=payload, headers=headers)
    assert response.status_code == 400
    if field:
        assert response.get_json()["details"]["field"] == field


@pytest.mark.database
def test_recompute_is_a_job_and_needs_the_permission(client, monkeypatch):
    viewer = _auth(monkeypatch, "user", "viewer")
    assert client.post(f"{BASE}/recompute", headers=viewer).status_code == 403
    admin = _auth(monkeypatch)
    body = client.post(f"{BASE}/recompute", headers=admin).get_json()
    assert body["status"] == "SUCCEEDED"
    assert body["customers"] > 0
