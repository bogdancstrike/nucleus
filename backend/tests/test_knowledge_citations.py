"""Ask your documents (§44), end to end against PostgreSQL and object storage: knowledge citations."""

from __future__ import annotations

import pytest

from src.core import llm
from tests.knowledge_support import API, _as, _collection, _file, fake_ai  # noqa: F401


@pytest.mark.database
def test_a_collection_reads_its_files_and_answers_with_citations(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    collection = _collection(client, headers, description="Company rules")
    assert collection["folder_id"] and collection["can_edit"] and collection["documents"] == []

    pdf = _file("travel.pdf", b"%PDF-1.4 travel")
    notes = _file("notes.md", b"# Notes\n\nThe office opens at 8am.\n\n## Parking\n\nParking is free for visitors.")
    added = client.post(f"{API}/collections/{collection['id']}/documents",
                        json={"file_ids": [pdf, notes]}, headers=headers)
    assert added.status_code == 201, added.get_json()
    assert len(added.get_json()["added"]) == 2

    detail = client.get(f"{API}/collections/{collection['id']}", headers=headers).get_json()
    by_name = {d["file"]["name"]: d for d in detail["documents"]}
    assert by_name["travel.pdf"]["status"] == "READY"
    assert by_name["travel.pdf"]["pages"] == 2 and by_name["travel.pdf"]["parser"] == "docling"
    assert by_name["travel.pdf"]["chunk_count"] >= 3
    assert by_name["travel.pdf"]["embedded_count"] == by_name["travel.pdf"]["chunk_count"]
    assert by_name["notes.md"]["parser"] == "text" and by_name["notes.md"]["status"] == "READY"
    assert detail["counts"]["ready"] == 2

    # Adding the same file again is skipped, not duplicated.
    again = client.post(f"{API}/collections/{collection['id']}/documents",
                        json={"file_ids": [pdf]}, headers=headers).get_json()
    assert again["added"] == [] and again["skipped"] == [pdf]

    asked = client.post(f"{API}/ask", json={"collection_id": collection["id"],
                                            "question": "How much may a hotel cost per night?"},
                        headers=headers)
    assert asked.status_code == 200, asked.get_json()
    answer = asked.get_json()
    assert answer["status"] == "ANSWERED"
    assert answer["citations"], answer
    first = answer["citations"][0]
    assert first["n"] == 1 and "[1]" in answer["answer"]
    assert first["file_name"] in ("travel.pdf", "notes.md")
    cited_hotel = [c for c in answer["citations"] if "180 EUR" in c["quote"]]
    assert cited_hotel and cited_hotel[0]["page"] == 1 and cited_hotel[0]["boxes"]

    # The passage endpoint gives the preview what it needs to mark it.
    passage = client.get(f"{API}/collections/{collection['id']}/passages/{first['chunk_id']}",
                         headers=headers).get_json()
    assert passage["file_id"] == first["file_id"]

    # A follow-up in the same thread is part of the same conversation.
    follow = client.post(f"{API}/ask", json={"collection_id": collection["id"], "thread_id": answer["thread_id"],
                                             "question": "And when must expense claims be filed?"},
                         headers=headers).get_json()
    assert follow["thread_id"] == answer["thread_id"]
    history = client.get(f"{API}/collections/{collection['id']}/history", headers=headers).get_json()
    assert [t["turns"] for t in history["threads"]] == [2]
    assert history["threads"][0]["title"].startswith("How much")
    assert len(client.get(f"{API}/collections/{collection['id']}/history?thread_id={answer['thread_id']}",
                          headers=headers).get_json()["items"]) == 2

    suggestions = client.get(f"{API}/collections/{collection['id']}/suggestions", headers=headers).get_json()
    assert any("hotels" in s.lower() for s in suggestions["items"])

    overview = client.get(f"{API}/overview", headers=headers).get_json()
    assert overview["collections"] >= 1 and overview["questions"] >= 2

    forgot = client.delete(f"{API}/collections/{collection['id']}/threads/{answer['thread_id']}",
                           headers=headers).get_json()
    assert forgot["removed"] == 2


@pytest.mark.database
def test_nothing_relevant_is_said_plainly(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    collection = _collection(client, headers)
    asked = client.post(f"{API}/ask", json={"collection_id": collection["id"], "question": "Who won the cup?"},
                        headers=headers).get_json()
    assert asked["status"] == "NO_ANSWER" and asked["citations"] == []


@pytest.mark.database
def test_a_real_model_answer_keeps_only_real_citations(client, monkeypatch, fake_ai):
    headers = _as(monkeypatch)
    collection = _collection(client, headers)
    client.post(f"{API}/collections/{collection['id']}/documents",
                json={"file_ids": [_file("travel.pdf", b"%PDF travel")]}, headers=headers)
    # A scripted model: it cites source 2 first, then 1, and invents a 9.
    llm.set_client(llm.FakeClient(script=["Claims take 30 days [2]. Hotels cap at 180 EUR [1][9]."]))
    answer = client.post(f"{API}/ask", json={"collection_id": collection["id"],
                                             "question": "hotel night cost and expense claims days"},
                         headers=headers).get_json()
    assert answer["answer"] == "Claims take 30 days [1]. Hotels cap at 180 EUR [2]."
    assert [c["n"] for c in answer["citations"]] == [1, 2]

    # A model that cannot be reached is a 503 with a code, never a 500.
    class Down(llm.FakeClient):
        def chat(self, *args, **kwargs):
            raise llm.LlmError("LLM_TIMEOUT", "slow", retryable=True)

    llm.set_client(Down(script=["unused"]))
    failed = client.post(f"{API}/ask", json={"collection_id": collection["id"], "question": "hotel night"},
                         headers=headers)
    assert failed.status_code == 503
