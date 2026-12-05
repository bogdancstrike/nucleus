"""Knowledge ingest and admin edges, driven through stand-in sessions where the database adds nothing."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest

from src.core.http.errors import ForbiddenError, NotFoundError, ValidationError
from src.services.knowledge.ingest import embedding, ingest_run


class _Session:
    """Answers `get` from a table of objects, and `execute` with fixed rows."""

    def __init__(self, objects=None, rows=()):
        self.objects, self.rows, self.added = objects or {}, list(rows), []

    def get(self, model, key):
        return self.objects.get((model.__name__, key))

    def execute(self, *_a, **_k):
        return SimpleNamespace(all=lambda: self.rows)

    def add(self, row):
        self.added.append(row)

    def flush(self):
        pass


def test_collection_counts_split_ready_failed_and_pending():
    from src.services.knowledge.collections.collection_rows import _counts

    cid = uuid4()
    rows = [(cid, "READY", 2, 10, 4), (cid, "FAILED", 1, 0, 0), (cid, "PARSING", 3, 0, 0)]
    assert _counts(None, []) == {}
    entry = _counts(_Session(rows=rows), [cid])[cid]
    assert (entry["ready"], entry["failed"], entry["pending"], entry["documents"]) == (2, 1, 3, 6)


def test_storing_passages_records_why_embeddings_are_missing_or_partial(monkeypatch):
    parsed = SimpleNamespace(warnings=[], pages=1, parser="text", outline=None, sections=[])
    document = SimpleNamespace(id=uuid4(), collection_id=uuid4())
    monkeypatch.setattr(embedding, "embed", lambda texts: (None, "LLM_UNAVAILABLE"))
    out = embedding.store(_Session(), document, parsed, passages=[])
    assert out["warnings"] == ["EMBEDDINGS_UNAVAILABLE:LLM_UNAVAILABLE", "NO_TEXT_EXTRACTED"]

    passage = {"ordinal": 0, "kind": "text", "text": "x", "heading_path": None, "page_from": 1, "page_to": 1,
               "boxes": None}
    monkeypatch.setattr(embedding, "MAX_EMBEDDED", 1)
    monkeypatch.setattr(embedding, "embed", lambda texts: ([[0.1]] * len(texts), None))
    out = embedding.store(_Session(), document, parsed, passages=[passage, {**passage, "ordinal": 1}])
    assert "EMBEDDED_FIRST_1" in out["warnings"]


def test_a_model_returning_the_wrong_number_of_vectors_is_bad_output(monkeypatch):
    from src.core import llm

    monkeypatch.setattr(llm, "get_client", lambda: SimpleNamespace(embed=lambda batch: []))
    assert embedding.embed(["one", "two"]) == (None, "LLM_BAD_OUTPUT")


def _ingest_with(monkeypatch, objects):
    session = _Session(objects)

    @contextmanager
    def scope():
        yield session

    monkeypatch.setattr(ingest_run, "session_scope", scope)
    from src.core.runtime import features

    monkeypatch.setattr(features, "job_allowed", lambda key: True)
    return session


def test_ingesting_a_vanished_document_does_nothing_and_a_missing_file_is_recorded(monkeypatch):
    _ingest_with(monkeypatch, {})
    assert ingest_run.run(uuid4()) is None

    doc_id = uuid4()
    document = SimpleNamespace(status="QUEUED", job_id=None, file=None)
    _ingest_with(monkeypatch, {("KnowledgeDocument", doc_id): document})
    ingest_run.run(doc_id)
    assert document.status == "FAILED" and document.error_code == "FILE_MISSING"


def test_bytes_missing_from_storage_fail_the_document(monkeypatch):
    from src.core.files import storage

    doc_id = uuid4()
    document = SimpleNamespace(status="QUEUED", job_id=None, file=SimpleNamespace(storage_key="k", name="a.txt"))
    _ingest_with(monkeypatch, {("KnowledgeDocument", doc_id): document})
    monkeypatch.setattr(storage, "for_config", lambda: SimpleNamespace(get=lambda key: 1 / 0))
    ingest_run.run(doc_id)
    assert document.error_code == "FILE_MISSING"


def test_admin_helpers_answer_their_edge_cases():
    from src.services.analytics.dashboard_links.link_state import _object
    from src.services.analytics.metric_watches.acknowledging import _require_answerable
    from src.services.people.organizations.org_summary import _people_by_organization
    from src.services.platform.audit.ledger_export import _export_columns
    from src.services.platform.audit.serializers import _json

    assert _people_by_organization(None, []) == {}
    with pytest.raises(ValidationError, match="JSON object"):
        _object([])
    fields = SimpleNamespace(by_name={"action": 1, "actor": 2})
    assert _export_columns({"columns": "action, actor"}, fields) == ["action", "actor"]
    with pytest.raises(ValidationError, match="Unknown export column"):
        _export_columns({"columns": "action,colour"}, fields)
    assert _json({"id": UUID(int=1), "n": Decimal("2.5"), "at": datetime(2026, 1, 1, tzinfo=timezone.utc)}) == {
        "id": "00000000-0000-0000-0000-000000000001", "n": 2.5, "at": "2026-01-01T00:00:00+00:00"}

    def refuse(permission):
        raise ForbiddenError("no")

    with pytest.raises(ForbiddenError):
        _require_answerable(None, SimpleNamespace(require=refuse))
    stranger = SimpleNamespace(can=lambda permission: False, user_id=uuid4())
    with pytest.raises(ForbiddenError):
        _require_answerable(SimpleNamespace(owner_id=uuid4(), recipient_ids=[]), stranger)
    with pytest.raises(NotFoundError):
        from src.services.analytics.dashboard_links.link_state import _link

        _link(SimpleNamespace(scalars=lambda *a, **k: SimpleNamespace(first=lambda: None)), uuid4(), uuid4())
