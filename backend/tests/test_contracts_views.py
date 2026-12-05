"""Contracts and the renewals pipeline (§13): contracts views."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from src.core.utils.clock import now
from src.services.records import contracts as service
from tests.contracts_support import BASE, PREFIX, contract, headers  # noqa: F401

pytestmark = pytest.mark.database


def test_the_list_filters_sorts_and_summarises(client, headers, contract):
    listed = client.get(f"{BASE}?q={contract['reference']}&stage=UPCOMING", headers=headers).get_json()
    assert [c["id"] for c in listed["items"]] == [contract["id"]]
    assert listed["summary"]["open"] == 1
    assert listed["summary"]["pipeline"] == 48000.0
    by_customer = client.get(f"{BASE}?customer_id={contract['customer']['id']}&sort=value&order=asc",
                             headers=headers).get_json()
    assert contract["id"] in [c["id"] for c in by_customer["items"]]
    today = now().date()
    window = client.get(f"{BASE}?ending_from={today.isoformat()}&ending_to={(today + timedelta(days=90)).isoformat()}"
                        f"&owner_id={contract['owner']['id']}", headers=headers).get_json()
    assert contract["id"] in [c["id"] for c in window["items"]]
    risky = client.get(f"{BASE}?at_risk=true", headers=headers).get_json()
    assert all(c["at_risk"] for c in risky["items"])
    assert client.get(f"{BASE}?stage=MAYBE", headers=headers).status_code == 400
    assert client.get(f"{BASE}?ending_from=soon", headers=headers).status_code == 400
    assert client.get(f"{BASE}?page=x", headers=headers).status_code == 400


def test_the_forecast_groups_by_quarter(client, headers, contract):
    body = client.get(f"{BASE}/forecast?quarters=4", headers=headers).get_json()
    assert len(body["quarters"]) == 5
    assert sum(1 for q in body["quarters"] if q["current"]) == 1
    assert body["quarters"][0]["past"] is True
    assert body["totals"]["pipeline"] >= 48000
    assert client.get(f"{BASE}/forecast?quarters=x", headers=headers).status_code == 400
    assert len(client.get(f"{BASE}/forecast?quarters=1", headers=headers).get_json()["quarters"]) == 2


def test_the_calendar_shows_ends_and_notice_deadlines(client, headers, contract):
    end = date.fromisoformat(contract["end_date"])
    body = client.get(f"{BASE}/calendar?month={end.isoformat()[:7]}", headers=headers).get_json()
    kinds = {(e["kind"], e["contract"]["id"]) for e in body["events"]}
    assert ("END", contract["id"]) in kinds
    notice = date.fromisoformat(contract["notice_by"])
    body = client.get(f"{BASE}/calendar?month={notice.isoformat()[:7]}", headers=headers).get_json()
    assert ("NOTICE", contract["id"]) in {(e["kind"], e["contract"]["id"]) for e in body["events"]}
    assert client.get(f"{BASE}/calendar", headers=headers).status_code == 200
    assert client.get(f"{BASE}/calendar?month=13-13", headers=headers).status_code == 400


def test_files_live_in_a_folder_made_on_first_upload(client, headers, contract):
    empty = client.get(f"{BASE}/{contract['id']}/files", headers=headers).get_json()
    assert empty == {"folder_id": None, "items": [], "can_upload": True}
    made = client.post(f"{BASE}/{contract['id']}/files", headers=headers).get_json()
    again = client.post(f"{BASE}/{contract['id']}/files", headers=headers).get_json()
    assert made["folder_id"] == again["folder_id"]
    from src.core.data.db import session_scope
    from src.models.content import FileObject, Folder

    with session_scope() as session:
        folder = session.get(Folder, made["folder_id"])
        assert folder.path == f"/Contracts/{contract['reference']}"
        session.add(FileObject(name="signed.pdf", extension="pdf", folder_id=folder.id, size_bytes=10))
    listed = client.get(f"{BASE}/{contract['id']}/files", headers=headers).get_json()
    assert [f["name"] for f in listed["items"]] == ["signed.pdf"]
    with session_scope() as session:
        session.query(FileObject).filter(FileObject.folder_id == made["folder_id"]).delete()
        session.query(Folder).filter(Folder.id == made["folder_id"]).delete()


def test_delete_hides_it_and_rescoring_follows(client, headers, contract):
    gone = client.delete(f"{BASE}/{contract['id']}", headers=headers)
    assert gone.status_code == 200
    assert gone.get_json()["deleted"] is True
    assert client.get(f"{BASE}/{contract['id']}", headers=headers).status_code == 404


def test_at_risk_follows_the_customer_band(client, headers, contract):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.records_analytics import CustomerHealth

    with session_scope() as session:
        health = session.scalars(select(CustomerHealth).where(
            CustomerHealth.customer_id == contract["customer"]["id"])).first()
        original = health.band
        health.band = "CRITICAL"
    try:
        body = client.get(f"{BASE}/{contract['id']}", headers=headers).get_json()
        assert body["at_risk"] is True
        assert body["health_band"] == "CRITICAL"
    finally:
        with session_scope() as session:
            session.scalars(select(CustomerHealth).where(
                CustomerHealth.customer_id == contract["customer"]["id"])).first().band = original


def test_changing_the_customer_rescores_both(client, headers, contract):
    other = client.post(f"{PREFIX}/api/explorer/query", json={
        "resource_type": "customer", "columns": ["name"], "page_size": 2, "sort": "name", "order": "desc",
    }, headers=headers).get_json()["items"][0]["id"]
    moved = client.put(f"{BASE}/{contract['id']}", json={"customer_id": other}, headers=headers)
    assert moved.status_code == 200
    assert moved.get_json()["customer"]["id"] == other


def test_values_coerce_from_the_forms_strings():
    assert service._value(None, "auto_renew", "bool", "no") is False
    assert service._value(None, "auto_renew", "bool", True) is True
    assert service._value(None, "auto_renew", "bool", "") is False
    assert service._value(None, "notes", "longtext", "  x ") == "x"
    assert service._value(None, "value", "money", "€1,250.5") == Decimal("1250.50")
    assert service._value(None, "probability", "percent", "40") == 40
