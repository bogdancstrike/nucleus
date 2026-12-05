"""Entity record detail (§8): records reading."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from tests.records_support import PREFIX, _a_ticket, _authenticate  # noqa: F401


def test_a_record_needs_a_bearer_token(client):
    assert client.get(f"{PREFIX}/api/records/ticket/{uuid4()}").status_code == 401


def test_extension_metadata_masks_secret_keys_recursively_without_mutating_storage():
    from src.core.audit import MASK
    from src.services.records.detail import _safe_metadata

    stored = {"source": "portal", "nested": [{"API_KEY": "private", "tag": "public"}]}
    assert _safe_metadata(stored) == {
        "source": "portal", "nested": [{"API_KEY": MASK, "tag": "public"}],
    }
    assert stored["nested"][0]["API_KEY"] == "private"


@pytest.mark.database
def test_detail_preserves_the_full_body_and_declares_its_presentation(client, monkeypatch):
    ticket = _a_ticket()
    body = client.get(f"{PREFIX}/api/records/ticket/{ticket.id}",
                      headers=_authenticate(monkeypatch)).get_json()
    assert body["content_fields"] == ["description"]
    assert next(field["value"] for field in body["fields"] if field["name"] == "description") == ticket.description
    assert body["metadata"] == (ticket.metadata_json or {})


@pytest.mark.database
def test_order_notes_are_available_even_when_not_selected_as_list_columns(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.business import Order

    with session_scope() as session:
        order = session.scalars(select(Order).where(Order.notes.isnot(None),
                                                   Order.deleted_at.is_(None)).limit(1)).one()
    body = client.get(f"{PREFIX}/api/records/order/{order.id}",
                      headers=_authenticate(monkeypatch)).get_json()
    assert body["content_fields"] == ["notes"]
    assert next(field["value"] for field in body["fields"] if field["name"] == "notes") == order.notes


@pytest.mark.database
def test_invalid_record_identifiers_do_not_match_the_uuid_route(client, monkeypatch):
    response = client.get(f"{PREFIX}/api/records/task/not-a-uuid", headers=_authenticate(monkeypatch))
    assert response.status_code == 404


@pytest.mark.database
def test_a_record_carries_every_field_its_declaration_publishes(client, monkeypatch):
    ticket = _a_ticket()
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/api/records/ticket/{ticket.id}", headers=headers).get_json()
    catalogue = client.get(f"{PREFIX}/api/explorer/catalog", headers=headers).get_json()
    declared = next(item for item in catalogue["items"] if item["key"] == "ticket")

    # The detail and the list read one declaration, so their field sets agree
    # by construction rather than by anybody remembering to update both.
    assert {field["name"] for field in body["fields"]} == {
        field["name"] for field in declared["fields"]
    }
    assert body["id"] == str(ticket.id)
    assert body["resource_type"] == "ticket"
    assert body["path"] == "/tickets"


@pytest.mark.database
def test_a_record_says_what_to_call_it_rather_than_leaving_a_uuid(client, monkeypatch):
    ticket = _a_ticket()

    body = client.get(
        f"{PREFIX}/api/records/ticket/{ticket.id}", headers=_authenticate(monkeypatch)
    ).get_json()

    # A heading reading "a1f3c8de-…" is a heading nobody can use.
    assert body["title"] == ticket.subject
    assert body["subtitle"] == ticket.reference
    assert body["status"] == ticket.status


@pytest.mark.database
def test_field_values_are_serialised_for_a_reader(client, monkeypatch):
    ticket = _a_ticket()

    body = client.get(
        f"{PREFIX}/api/records/ticket/{ticket.id}", headers=_authenticate(monkeypatch)
    ).get_json()
    by_name = {field["name"]: field for field in body["fields"]}

    # Dates as ISO strings, UUIDs as strings, labels and kinds alongside — the
    # page renders what it is given rather than reimplementing the catalogue.
    assert isinstance(by_name["created_at"]["value"], str)
    assert by_name["created_at"]["kind"] == "datetime"
    assert by_name["sla_breached"]["kind"] == "bool"
    assert by_name["assignee_id"]["label"] == "Assignee ID"


@pytest.mark.database
def test_an_unknown_entity_and_a_missing_record_are_both_client_errors(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    unknown_kind = client.get(f"{PREFIX}/api/records/secrets/{uuid4()}", headers=headers)
    missing = client.get(f"{PREFIX}/api/records/ticket/{uuid4()}", headers=headers)

    assert unknown_kind.status_code == 400
    assert "ticket" in unknown_kind.get_json()["details"]["available"]
    assert missing.status_code == 404
