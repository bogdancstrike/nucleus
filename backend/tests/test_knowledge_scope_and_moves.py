"""Asking across several collections, and moving a document between collections without reading it again."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.knowledge_support import API, _as, _collection, _file, fake_ai  # noqa: F401

pytestmark = pytest.mark.database

PARKING = b"# Office\n\nParking is free for visitors on weekdays."
HOTEL = b"# Travel\n\nA hotel may cost at most 180 EUR per night in capital cities."


def _with(client, headers, name: str, body: bytes) -> tuple[dict, str, str]:
    collection = _collection(client, headers)
    file_id = _file(name, body)
    added = client.post(f"{API}/collections/{collection['id']}/documents", json={"file_ids": [file_id]},
                        headers=headers).get_json()
    return collection, added["added"][0]["id"], file_id


def test_a_question_is_answered_across_every_collection_in_its_scope(client, monkeypatch, fake_ai):  # noqa: F811
    headers = _as(monkeypatch)
    office, _d, _f = _with(client, headers, "office.md", PARKING)
    travel, _d2, _f2 = _with(client, headers, "travel.md", HOTEL)
    ask = {"collection_id": office["id"], "collection_ids": [travel["id"]], "question": "How much may a hotel cost?"}
    answer = client.post(f"{API}/ask", json=ask, headers=headers).get_json()
    assert answer["collection_id"] == office["id"] and answer["collection_ids"] == [office["id"], travel["id"]]
    assert answer["citations"] and {c["collection_id"] for c in answer["citations"]} <= {office["id"], travel["id"]}
    assert any(c["collection_id"] == travel["id"] and "180 EUR" in c["quote"] for c in answer["citations"])

    alone = client.post(f"{API}/ask", json={"collection_id": office["id"], "question": "How much may a hotel cost?"},
                        headers=headers).get_json()
    assert alone["collection_ids"] == [office["id"]] and not any("180 EUR" in c["quote"] for c in alone["citations"])
    first = client.post(f"{API}/ask", json={"collection_ids": [travel["id"]], "question": "hotel cost"},
                        headers=headers).get_json()
    assert first["collection_id"] == travel["id"]


def test_a_scope_the_reader_cannot_see_or_that_is_not_a_list_is_refused(client, monkeypatch, fake_ai):  # noqa: F811
    theirs = _collection(client, _as(monkeypatch, "manager", "manager"))
    headers = _as(monkeypatch)
    mine = _collection(client, headers)
    question = {"collection_id": mine["id"], "question": "Anything?"}
    assert client.post(f"{API}/ask", json={**question, "collection_ids": [theirs["id"]]},
                       headers=headers).status_code == 404
    for bad in ("x", [], ["not-an-id"]):
        assert client.post(f"{API}/ask", json={**question, "collection_ids": bad}, headers=headers).status_code == 400


def test_a_moved_document_keeps_its_passages_and_is_audited(client, monkeypatch, fake_ai):  # noqa: F811
    from src.core.data.db import session_scope
    from src.models.content.knowledge import KnowledgeChunk
    from src.models.platform import AuditLog

    headers = _as(monkeypatch)
    travel, document, file_id = _with(client, headers, "travel.md", HOTEL)
    office = _collection(client, headers)
    url = f"{API}/collections/{travel['id']}/documents/{document}/move"
    moved = client.post(url, json={"to_collection_id": office["id"]}, headers=headers)
    assert moved.status_code == 200, moved.get_json()
    body = moved.get_json()
    assert body["collection_id"] == office["id"] and body["moved_from"] == travel["id"] and body["status"] == "READY"
    with session_scope() as session:
        homes = set(session.scalars(select(KnowledgeChunk.collection_id).where(KnowledgeChunk.document_id == document)))
        assert homes == {__import__("uuid").UUID(office["id"])}
        assert session.scalars(select(AuditLog).where(AuditLog.resource_id == office["id"])
                               .where(AuditLog.message.like("moved travel.md%"))).first() is not None
    answer = client.post(f"{API}/ask", json={"collection_id": office["id"], "question": "hotel cost per night"},
                         headers=headers).get_json()
    assert any("180 EUR" in c["quote"] for c in answer["citations"])
    assert client.post(url, json={"to_collection_id": office["id"]}, headers=headers).status_code == 404


def test_a_move_needs_a_target_it_may_change_and_refuses_a_duplicate(client, monkeypatch, fake_ai):  # noqa: F811
    theirs = _collection(client, _as(monkeypatch, "manager", "manager"))
    headers = _as(monkeypatch)
    travel, document, file_id = _with(client, headers, "travel.md", HOTEL)
    copy = _collection(client, headers)
    client.post(f"{API}/collections/{copy['id']}/documents", json={"file_ids": [file_id]}, headers=headers)
    url = f"{API}/collections/{travel['id']}/documents/{document}/move"
    duplicate = client.post(url, json={"to_collection_id": copy["id"]}, headers=headers)
    assert duplicate.status_code == 409 and duplicate.get_json()["details"]["collection_id"] == copy["id"]
    assert client.post(url, json={"to_collection_id": theirs["id"]}, headers=headers).status_code == 404
    assert client.post(url, json={}, headers=headers).status_code == 400
    assert client.post(url, json={"to_collection_id": travel["id"]}, headers=headers).status_code == 400
