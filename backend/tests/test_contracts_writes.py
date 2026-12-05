"""Contracts and the renewals pipeline (§13): contracts writes."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.services.records import contracts as service
from tests.contracts_support import BASE, PREFIX, _auth, contract, headers  # noqa: F401

pytestmark = pytest.mark.database


def test_contracts_need_a_token(client):
    assert client.get(BASE).status_code == 401


def test_create_names_it_and_fills_the_defaults(contract):
    assert contract["reference"].startswith("CTR-")
    assert contract["stage"] == "UPCOMING"
    assert contract["probability"] == 50
    assert contract["value"] == 48000.0
    assert contract["billing"] == "ANNUAL"
    assert contract["term_months"] in (12, 11)
    assert contract["notice_by"]
    assert contract["can_edit"] is True
    assert contract["days_to_end"] == 65


def test_a_viewer_reads_but_cannot_write(client, monkeypatch, contract):
    viewer = _auth(monkeypatch, "user", "viewer")
    assert client.get(f"{BASE}/{contract['id']}", headers=viewer).status_code == 200
    assert client.put(f"{BASE}/{contract['id']}", json={"title": "x"}, headers=viewer).status_code == 403
    assert client.post(BASE, json={}, headers=viewer).status_code == 403
    assert client.post(f"{BASE}/{contract['id']}/move", json={"stage": "COMMITTED"}, headers=viewer).status_code == 403


@pytest.mark.parametrize("change,field", [
    ({"value": "lots"}, "value"),
    ({"value": -1}, "value"),
    ({"probability": 140}, "probability"),
    ({"term_months": 0}, "term_months"),
    ({"stage": "MAYBE"}, "stage"),
    ({"currency": "BTC"}, "currency"),
    ({"start_date": "soon"}, "start_date"),
    ({"auto_renew": "perhaps"}, "auto_renew"),
    ({"title": "x" * 201}, "title"),
    ({"end_date": "2000-01-01"}, "end_date"),
    ({"title": ""}, "title"),
])
def test_a_bad_edit_is_refused_and_names_its_field(client, headers, contract, change, field):
    response = client.put(f"{BASE}/{contract['id']}", json=change, headers=headers)
    assert response.status_code == 400, response.get_json()
    assert response.get_json()["details"]["field"] == field


def test_unknown_fields_missing_references_and_empty_edits(client, headers, contract):
    unknown = client.put(f"{BASE}/{contract['id']}", json={"colour": "red"}, headers=headers)
    assert unknown.status_code == 400
    assert unknown.get_json()["details"]["fields"] == ["colour"]
    missing = client.put(f"{BASE}/{contract['id']}", json={"owner_id": str(uuid4())}, headers=headers)
    assert missing.status_code == 404
    assert client.put(f"{BASE}/{contract['id']}", json={}, headers=headers).status_code == 400
    assert client.put(f"{BASE}/{contract['id']}", json=[1], headers=headers).status_code == 400
    assert client.post(BASE, json={"title": "No customer"}, headers=headers).status_code == 400
    assert client.get(f"{BASE}/{uuid4()}", headers=headers).status_code == 404


def test_an_edit_is_audited_and_a_lost_race_refused(client, headers, contract):
    edited = client.put(f"{BASE}/{contract['id']}", json={
        "value": "52,500", "auto_renew": "yes", "notes": "Uplift agreed", "expected_updated_at": contract["updated_at"],
    }, headers=headers)
    assert edited.status_code == 200, edited.get_json()
    assert edited.get_json()["value"] == 52500.0
    assert edited.get_json()["auto_renew"] is True
    stale = client.put(f"{BASE}/{contract['id']}", json={"value": 1, "expected_updated_at": "2001-01-01T00:00:00"},
                       headers=headers)
    assert stale.status_code == 409
    bad = client.put(f"{BASE}/{contract['id']}", json={"value": 1, "expected_updated_at": "yesterday"}, headers=headers)
    assert bad.status_code == 400
    trail = client.get(f"{PREFIX}/api/records/contract/{contract['id']}/versions", headers=headers).get_json()
    assert [v["action"] for v in trail["versions"]] == ["CREATE", "UPDATE"]
    assert set(trail["versions"][-1]["changed"]) == {"value", "auto_renew", "notes"}


def test_the_board_moves_cards_between_stages_and_ranks_them(client, headers, contract):
    second = client.post(BASE, json={
        "title": "Probe two", "customer_id": contract["customer"]["id"], "value": 1000,
        "start_date": "2026-01-01", "end_date": "2027-01-01", "stage": "NEGOTIATION",
    }, headers=headers).get_json()
    assert second["probability"] == 65
    moved = client.post(f"{BASE}/{contract['id']}/move",
                        json={"stage": "NEGOTIATION", "before_id": second["id"]}, headers=headers)
    assert moved.status_code == 200, moved.get_json()
    assert moved.get_json()["stage"] == "NEGOTIATION"
    assert moved.get_json()["probability"] == 65
    assert moved.get_json()["rank"] < second["rank"]

    board = client.get(f"{BASE}/board?q=Probe", headers=headers).get_json()
    assert [c["stage"] for c in board["columns"]] == list(service.STAGES)
    negotiation = next(c for c in board["columns"] if c["stage"] == "NEGOTIATION")
    ids = [card["id"] for card in negotiation["cards"]]
    assert ids.index(contract["id"]) < ids.index(second["id"])
    assert negotiation["value"] >= 49000

    won = client.post(f"{BASE}/{contract['id']}/move", json={"stage": "renewed", "probability": 100}, headers=headers)
    assert won.get_json()["closed_at"]
    lost = client.post(f"{BASE}/{second['id']}/move",
                       json={"stage": "CHURNED", "churn_reason": "Budget cut"}, headers=headers).get_json()
    assert lost["probability"] == 0
    assert lost["churn_reason"] == "Budget cut"
    # Same place again is not an edit, but the card is touched.
    again = client.post(f"{BASE}/{second['id']}/move", json={"stage": "CHURNED"}, headers=headers)
    assert again.status_code == 200
    # Into an empty filtered column, and at the end of one.
    third = client.post(BASE, json={
        "title": "Probe three", "customer_id": contract["customer"]["id"], "value": 10,
        "start_date": "2026-01-01", "end_date": "2027-01-01",
    }, headers=headers).get_json()
    assert client.post(f"{BASE}/{third['id']}/move", json={"stage": "COMMITTED", "before_id": str(uuid4())},
                       headers=headers).status_code == 200
    assert client.post(f"{BASE}/{third['id']}/move", json={"stage": "NOPE"}, headers=headers).status_code == 400
    assert client.post(f"{BASE}/{third['id']}/move", json=[], headers=headers).status_code == 400
    trail = client.get(f"{PREFIX}/api/records/contract/{contract['id']}/versions", headers=headers).get_json()
    assert trail["versions"][-1]["action"] == "STATUS_CHANGE"
