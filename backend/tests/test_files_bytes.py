"""The file manager, end to end against real object storage (§20): files bytes."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.files_support import FILES, _authenticate, _begin, _put  # noqa: F401


@pytest.mark.database
def test_bytes_larger_than_declared_are_refused_and_removed(client, monkeypatch):
    """The presigned PUT has no length condition, so the confirm checks."""
    from src.core.files import storage

    headers = _authenticate(monkeypatch)
    opening = _begin(client, headers, f"small-{uuid4().hex[:6]}.txt", 4)
    status = _put(opening["upload"]["url"], b"far more than four bytes", "text/plain")
    if status >= 400:
        pytest.skip(f"object storage refused the upload ({status}); is MinIO running?")

    refused = client.post(f"{FILES}/{opening['file']['id']}/confirm", headers=headers)
    assert refused.status_code == 400
    assert refused.get_json()["details"]["declared"] == 4
    key = storage.for_config()
    from src.core.data.db import session_scope
    from src.models.content import FileObject

    with session_scope() as session:
        row = session.get(FileObject, opening["file"]["id"])
        assert row.status == "UPLOADING"
        assert key.stat(row.storage_key) is None


@pytest.mark.database
def test_only_the_uploader_finishes_an_upload(client, monkeypatch):
    """Otherwise a colleague's bytes appear behind somebody else's name."""
    from tests.personas import as_each

    headers = as_each(monkeypatch)
    opening = _begin(client, headers("manager"), f"theirs-{uuid4().hex[:6]}.txt", 3)
    file_id = opening["file"]["id"]
    assert client.post(f"{FILES}/{file_id}/confirm", headers=headers("operator")).status_code == 403
    assert client.post(
        f"{FILES}/{file_id}/content", data=b"abc", headers=headers("operator")
    ).status_code == 403
