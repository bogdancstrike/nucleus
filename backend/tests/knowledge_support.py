"""Shared fixtures and helpers for the knowledge tests."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.config import Config
from src.core import llm
from src.core.runtime import background
from src.services.knowledge import ingest as ingest
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


API = f"{PREFIX}/api/knowledge"


def _as(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"kn-{username}"),
    )
    return {"Authorization": f"Bearer kn-{username}"}


def stub_converter(data: bytes, filename: str) -> dict:
    """What Docling answers for a two-page policy document."""
    if b"BROKEN" in data:
        return {"ok": False, "code": "FILE_PARSE_ERROR", "detail": "could not convert"}
    return {
        "ok": True, "device": "cpu", "pages": 2, "warnings": ["DOCLING_CPU"],
        "outline": [{"title": "Travel policy", "page": 1}, {"title": "Hotels", "page": 1},
                    {"title": "Expense claims", "page": 2}],
        "sections": [
            {"kind": "text", "text": "Travel policy", "heading_path": ["Travel policy"], "page_from": 1, "page_to": 1,
             "boxes": [{"page": 1, "x": 0.4, "y": 0.1, "w": 0.2, "h": 0.02}]},
            {"kind": "text", "text": "Hotels may cost at most 180 EUR per night in any city.",
             "heading_path": ["Travel policy", "Hotels"], "page_from": 1, "page_to": 1,
             "boxes": [{"page": 1, "x": 0.13, "y": 0.2, "w": 0.7, "h": 0.01}]},
            {"kind": "table", "text": "| Grade | Limit |\n|---|---|\n| A | 180 |\n| B | 150 |",
             "heading_path": ["Travel policy", "Hotels"], "page_from": 1, "page_to": 1, "boxes": []},
            {"kind": "text", "text": "Expense claims must be filed within 30 days of the trip, with receipts.",
             "heading_path": ["Expense claims"], "page_from": 2, "page_to": 2,
             "boxes": [{"page": 2, "x": 0.13, "y": 0.13, "w": 0.5, "h": 0.01}]},
        ],
    }


@pytest.fixture()
def fake_ai():
    llm.set_client(llm.FakeClient())
    ingest.set_converter(stub_converter)
    with background.synchronous():
        yield
    llm.set_client(None)
    ingest.set_converter(None)


def _file(name: str, body: bytes):
    """A READY file in the file manager with its bytes in storage."""
    from src.core.files import storage
    from src.core.data.db import session_scope
    from src.models.content import FileObject

    key = storage.key_for("files", "tests", f"{uuid4().hex}-{name}")
    storage.for_config().put(key, body, content_type="application/octet-stream")
    with session_scope() as session:
        row = FileObject(name=name, extension=storage.extension_of(name), kind="DOCUMENT",
                         size_bytes=len(body), storage_key=key, status="READY", visibility="PRIVATE")
        session.add(row)
        session.flush()
        return str(row.id)


def _collection(client, headers, **extra) -> dict:
    response = client.post(f"{API}/collections", json={"name": f"Policies {uuid4().hex[:6]}", **extra},
                           headers=headers)
    assert response.status_code == 201, response.get_json()
    return response.get_json()
