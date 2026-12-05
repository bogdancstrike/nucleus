"""Seeders run over a database with nothing in it: they write nothing and fail nothing."""

from __future__ import annotations

from types import SimpleNamespace

from tests.patching import patch_package


class _Nothing:
    """A session over an empty database: every lookup finds nothing."""

    def scalar(self, *_a, **_k):
        return None

    def scalars(self, *_a, **_k):
        return _Rows()

    def flush(self):
        pass

    def add(self, _row):
        pass

    def begin_nested(self):
        from contextlib import nullcontext

        return nullcontext()


class _Rows(list):
    def first(self):
        return None

    def all(self):
        return []

    def unique(self):
        return self


def test_seeders_that_find_no_admin_no_users_and_no_personas_write_nothing(monkeypatch):
    from src.seed import developers, report_documents
    from src.seed.decisions.personas import _personas, _system
    from src.seed.records_analytics import record_links

    assert developers._admin(_Nothing()) is None
    assert developers.populate(_Nothing()) == {"examples": 0, "usage_rows": 0}
    assert report_documents.seed(_Nothing())["documents"] == 0
    assert _personas(_Nothing()) == {}
    person = SimpleNamespace(id=None, email="ada@nucleus.example", username="admin", full_name="Ada")
    assert _system(_Nothing(), person).role_code == "ADMINISTRATOR"
    monkeypatch.setattr(record_links, "_persona", lambda session, name: None)
    assert record_links._links(_Nothing()) == 0


def test_example_capture_skips_unmapped_routes_and_calls_that_fail(monkeypatch):
    from src.seed import developers

    def boom(session, principal):
        raise RuntimeError("no such row")

    monkeypatch.setattr(developers, "_admin", lambda session: SimpleNamespace(user_id=None))
    monkeypatch.setattr(developers, "_examples", lambda: [
        ("GET", "/api/not-mapped", "/x", boom), ("GET", "/api/files", "/platform/api/files", boom)])
    assert developers.populate(_Nothing())["examples"] == 0


def test_a_report_document_seed_that_fails_is_skipped_not_fatal(monkeypatch):
    from src.seed import report_documents

    monkeypatch.setattr(report_documents, "seed", lambda session: 1 / 0)
    assert report_documents.seed_safely(_Nothing()) == {"documents": 0, "skipped": "ZeroDivisionError"}


def test_an_import_run_watches_only_a_dataset_with_a_status_like_field(monkeypatch):
    from src.seed.operations.import_runs import _watchable
    from src.services.records import explorer

    assert _watchable("no-such-dataset") is None
    bare = SimpleNamespace(status_field="", fields=SimpleNamespace(by_name={}))
    patch_package(monkeypatch, explorer, "resources", lambda: {"bare": bare})
    assert _watchable("bare") is None


def test_blob_writing_skips_keyless_rows_and_replaces_only_its_own_placeholder(tmp_path):
    from src.core.files.storage import LocalStorage
    from src.seed.blobs.writing import _legacy_pixel, materialise

    store = LocalStorage(str(tmp_path), secret="s", prefix="/blob")
    store.put("old.png", _legacy_pixel(), content_type="image/png")

    def row(key):
        return SimpleNamespace(storage_key=key, name="Logo.png", extension="png", preview_text=None,
                               mime_type="image/png", size_bytes=0, checksum=None)

    rows = [(row(None), None), (row("old.png"), "/Brand")]
    session = SimpleNamespace(execute=lambda *a, **k: SimpleNamespace(all=lambda: rows), flush=lambda: None)
    counts = materialise(session, store)
    assert counts["already_present"] == 1 and counts["upgraded"] == 1
    assert store.get("old.png") != _legacy_pixel()
