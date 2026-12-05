"""Ask your documents (§44), end to end against PostgreSQL and object storage: knowledge failures."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.services.knowledge import ingest as ingest
from tests.knowledge_support import API, _as, _collection, _file, fake_ai, stub_converter  # noqa: F401


@pytest.mark.database
def test_a_failed_reading_is_recorded_and_can_be_reprocessed(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    collection = _collection(client, headers)
    broken = _file("broken.pdf", b"BROKEN")
    added = client.post(f"{API}/collections/{collection['id']}/documents",
                        json={"file_ids": [broken]}, headers=headers).get_json()
    document_id = added["added"][0]["id"]
    document = client.get(f"{API}/collections/{collection['id']}/documents/{document_id}", headers=headers).get_json()
    assert document["status"] == "FAILED" and document["error_code"] == "FILE_PARSE_ERROR"

    from src.core.data.db import session_scope
    from src.models.platform import BackgroundJob

    with session_scope() as session:
        job = session.get(BackgroundJob, document["job_id"])
        assert job.kind == "INGEST" and job.status == "FAILED"

    ingest.set_converter(lambda data, name: stub_converter(b"fixed", name))
    redone = client.post(f"{API}/collections/{collection['id']}/documents/{document_id}/reprocess", headers=headers)
    assert redone.status_code == 202
    document = client.get(f"{API}/collections/{collection['id']}/documents/{document_id}", headers=headers).get_json()
    assert document["status"] == "READY"

    removed = client.delete(f"{API}/collections/{collection['id']}/documents/{document_id}", headers=headers)
    assert removed.get_json()["removed"] is True
    assert client.get(f"{API}/collections/{collection['id']}/documents/{document_id}",
                      headers=headers).status_code == 404


@pytest.mark.database
def test_files_that_cannot_be_read_are_refused(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    collection = _collection(client, headers)
    url = f"{API}/collections/{collection['id']}/documents"
    assert client.post(url, json={"file_ids": []}, headers=headers).status_code == 400
    assert client.post(url, json={"file_ids": [_file("tool.zip", b"PK")]}, headers=headers).status_code == 400
    assert client.post(url, json={"file_ids": [str(uuid4())]}, headers=headers).status_code == 404


@pytest.mark.database
def test_only_the_audience_sees_a_collection(client, monkeypatch, fake_ai):
    owner = _as(monkeypatch, "manager", "manager")
    private = _collection(client, owner)
    public = _collection(client, owner, scope="PUBLIC")

    reader = _as(monkeypatch, "analyst", "analyst")
    seen = {c["id"] for c in client.get(f"{API}/collections", headers=reader).get_json()["items"]}
    assert public["id"] in seen and private["id"] not in seen
    assert client.get(f"{API}/collections/{private['id']}", headers=reader).status_code == 404
    assert client.post(f"{API}/ask", json={"collection_id": private["id"], "question": "x"},
                       headers=reader).status_code == 404
    # Seeing is not owning: only the owner changes it.
    assert client.put(f"{API}/collections/{public['id']}", json={"name": "Mine now"},
                      headers=reader).status_code == 403

    owner = _as(monkeypatch, "manager", "manager")
    shared = client.put(f"{API}/collections/{private['id']}", json={"scope": "SHARED", "member_ids": []},
                        headers=owner).get_json()
    assert shared["scope"] == "SHARED"
    renamed = client.put(f"{API}/collections/{private['id']}",
                         json={"name": "Renamed", "description": "d", "color": "#112233"}, headers=owner).get_json()
    assert renamed["name"] == "Renamed" and renamed["color"] == "#112233"
    mine = client.get(f"{API}/collections?scope=mine&q=Renamed", headers=owner).get_json()
    assert [c["id"] for c in mine["items"]] == [private["id"]]
    assert client.delete(f"{API}/collections/{private['id']}", headers=owner).get_json()["deleted"]
    assert client.get(f"{API}/collections/{private['id']}", headers=owner).status_code == 404


@pytest.mark.database
def test_a_viewer_may_ask_but_not_build(client, monkeypatch, fake_ai):
    viewer = _as(monkeypatch, "user", "user")
    assert client.get(f"{API}/collections", headers=viewer).get_json()["can_create"] is False
    assert client.post(f"{API}/collections", json={"name": "x"}, headers=viewer).status_code == 403


@pytest.mark.database
def test_validation(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    assert client.post(f"{API}/collections", json={"name": " "}, headers=headers).status_code == 400
    assert client.post(f"{API}/collections", json={"name": "x" * 200}, headers=headers).status_code == 400
    collection = _collection(client, headers)
    assert client.post(f"{API}/ask", json={"collection_id": collection["id"], "question": ""},
                       headers=headers).status_code == 400
    assert client.post(f"{API}/ask", json={"collection_id": collection["id"], "question": "x" * 3000},
                       headers=headers).status_code == 400


def test_chunks_never_cross_a_page_and_grow_to_the_target():
    sections = [ingest.Section(text="A" * 600, page_from=1, heading_path=["H"]),
                ingest.Section(text="B" * 600, page_from=1, heading_path=["H"]),
                ingest.Section(text="C" * 600, page_from=1, heading_path=["H"]),
                ingest.Section(text="D", page_from=2, heading_path=["H"]),
                ingest.Section(text="  "),
                ingest.Section(text="x. " * 1200, page_from=3)]
    chunks = ingest.chunk(sections)
    assert [c["page_from"] for c in chunks[:3]] == [1, 1, 2]
    assert len(chunks[0]["text"]) == 1202
    assert all(len(c["text"]) <= ingest.HARD_LIMIT for c in chunks)
    assert [c["ordinal"] for c in chunks] == list(range(len(chunks)))


def test_long_tables_split_on_rows_with_the_header():
    table = "| a | b |\n|---|---|\n" + "\n".join(f"| {i} | {'x' * 60} |" for i in range(80))
    pieces = ingest.chunk([ingest.Section(text=table, kind="table", page_from=1)])
    assert len(pieces) > 1 and all(p["text"].startswith("| a | b |") for p in pieces)
