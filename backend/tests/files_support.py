"""Shared fixtures and helpers for the files tests."""

from __future__ import annotations

import urllib.error
import urllib.request
from uuid import uuid4

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


FILES = f"{PREFIX}/api/files"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"files-{username}"),
    )
    return {"Authorization": f"Bearer files-{username}"}


def _put(url: str, body: bytes, content_type: str) -> int:
    """Upload the way a browser does: straight at storage, past this process."""
    request = urllib.request.Request(
        url, method="PUT", data=body, headers={"Content-Type": content_type}
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return int(response.status)
    except urllib.error.HTTPError as exc:
        return int(exc.code)


@pytest.fixture()
def uploaded(client, monkeypatch, has_database):
    """A file this test owns, uploaded for real and removed afterwards."""
    if not has_database:
        pytest.skip("needs PostgreSQL")

    headers = _authenticate(monkeypatch)
    name = f"probe-{uuid4().hex[:8]}.md"
    body = f"# {name}\n\nUploaded by the test suite.\n".encode()

    begun = client.post(
        FILES, json={"name": name, "size_bytes": len(body), "mime_type": "text/markdown"},
        headers=headers,
    )
    assert begun.status_code == 201, begun.get_json()
    opening = begun.get_json()

    status = _put(opening["upload"]["url"], body, "text/markdown")
    if status >= 400:
        pytest.skip(f"object storage refused the upload ({status}); is MinIO running?")

    confirmed = client.post(
        f"{FILES}/{opening['file']['id']}/confirm", headers=_authenticate(monkeypatch)
    )
    assert confirmed.status_code == 200, confirmed.get_json()

    yield confirmed.get_json(), body, headers

    client.delete(f"{FILES}/{opening['file']['id']}", headers=_authenticate(monkeypatch))


def _begin(client, headers, name: str, size: int) -> dict:
    begun = client.post(FILES, json={"name": name, "size_bytes": size}, headers=headers)
    assert begun.status_code == 201, begun.get_json()
    return begun.get_json()
