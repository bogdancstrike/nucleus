"""Ask your documents (§44), end to end against PostgreSQL and object storage: knowledge converter."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.core import llm
from src.services.knowledge import ingest as ingest
from tests.knowledge_support import API, _as, _collection, _file, fake_ai  # noqa: F401


def test_text_files_are_read_here():
    parsed = ingest.parse(b"# Title\nIntro\n\nBody one.\n\n## Sub\n\nBody two.", "a.md")
    assert parsed.parser == "text" and [o["title"] for o in parsed.outline] == ["Title", "Sub"]
    assert ingest.parse(b"a,b\n1,2\n", "a.csv").sections[1].text == "1,2"
    with pytest.raises(ingest.IngestError):
        ingest.parse(b"", "a.zip")


def test_the_converter_failures_have_codes(monkeypatch):
    import requests

    class Response:
        def __init__(self, status, body=None):
            self.status_code, self._body = status, body

        def json(self):
            if self._body is None:
                raise ValueError
            return self._body

    for status, code in ((415, "FILE_UNSUPPORTED"), (413, "FILE_TOO_LARGE"), (500, "FILE_CONVERTER_UNAVAILABLE"),
                         (200, "FILE_PARSE_ERROR")):
        monkeypatch.setattr(requests, "post", lambda *a, _s=status, **k: Response(_s))
        with pytest.raises(ingest.IngestError) as error:
            ingest.docling_convert(b"x", "a.pdf")
        assert error.value.code == code

    def unreachable(*_a, **_k):
        raise requests.ConnectionError("no")

    monkeypatch.setattr(requests, "post", unreachable)
    with pytest.raises(ingest.IngestError):
        ingest.docling_convert(b"x", "a.pdf")
    monkeypatch.setattr(requests, "post", lambda *a, **k: Response(200, {"ok": True, "sections": []}))
    assert ingest.docling_convert(b"x", "a.pdf") == {"ok": True, "sections": []}


def test_embeddings_degrade_instead_of_failing():
    class Down(llm.FakeClient):
        def embed(self, texts):
            raise llm.LlmError("LLM_UNAVAILABLE", "down")

    llm.set_client(Down())
    try:
        assert ingest.embed(["a"]) == (None, "LLM_UNAVAILABLE")
        assert ingest.embed_query("a") is None
        assert ingest.embed([]) == ([], None)
    finally:
        llm.set_client(None)


def test_citations_are_renumbered_by_first_appearance():
    from src.services.knowledge import collections as knowledge

    sources = [{"n": n, "chunk_id": str(n), "document_id": "d", "file_id": "f", "file_name": "a.pdf",
                "extension": "pdf", "page": n, "heading": "", "text": f"text {n}", "boxes": [], "score": 0.1}
               for n in (1, 2, 3)]
    text, citations = knowledge.cite("B [3] and A [1][3] and nothing [7].", sources)
    assert text == "B [1] and A [2][1] and nothing ."
    assert [(c["n"], c["page"]) for c in citations] == [(1, 3), (2, 1)]


def test_the_vector_type_round_trips():
    from src.models.content.vector import Vector, from_text, to_text

    assert to_text([1, 2.5]) == "[1.0,2.5]" and to_text(None) is None and to_text("[1]") == "[1]"
    assert from_text("[1,2.5]") == [1.0, 2.5] and from_text(None) is None
    assert from_text([1, 2]) == [1.0, 2.0] and from_text("[]") == []
    column = Vector()
    assert column.get_col_spec() == "vector"
    assert column.bind_processor(None)([1]) == "[1.0]"
    assert column.result_processor(None, None)("[3]") == [3.0]


@pytest.mark.database
def test_a_document_over_the_converter_limit_is_refused(client, monkeypatch, fake_ai):
    from src.core.data.db import session_scope
    from src.models.content import FileObject

    headers = _as(monkeypatch)
    collection = _collection(client, headers)
    big = _file("huge.pdf", b"%PDF")
    with session_scope() as session:
        session.get(FileObject, big).size_bytes = 60 * 1024 * 1024
    refused = client.post(f"{API}/collections/{collection['id']}/documents", json={"file_ids": [big]}, headers=headers)
    assert refused.status_code == 400 and "50 MB" in refused.get_json()["message"]
    assert client.get(f"{API}/collections", headers=headers).get_json()["max_document_bytes"] == 50 * 1024 * 1024


def test_job_references_need_no_sequence():
    """Concurrent adds raced on MAX(reference); the reference is now derived."""
    from types import SimpleNamespace
    from uuid import uuid4

    document = SimpleNamespace(id=uuid4())
    first, second = ingest._reference(document), ingest._reference(document)
    assert first.startswith(f"ING-{document.id.hex[:12].upper()}-") and first != second
    assert len(first) <= 32
