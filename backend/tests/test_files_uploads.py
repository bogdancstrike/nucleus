"""The file manager, end to end against real object storage (§20): files uploads."""

from __future__ import annotations

import urllib.error
import urllib.request
from uuid import uuid4

import pytest

from tests.files_support import FILES, _authenticate, uploaded  # noqa: F401


def test_files_need_a_bearer_token(client):
    assert client.get(f"{FILES}/tree").status_code == 401
    assert client.get(FILES).status_code == 401


@pytest.mark.database
def test_the_tree_says_which_store_is_answering(client, monkeypatch):
    """The local fallback streams every byte through this process, which is a
    trade nobody should make in a deployment without knowing it."""
    body = client.get(f"{FILES}/tree", headers=_authenticate(monkeypatch)).get_json()

    assert body["store"] in ("object", "local")
    assert body["max_upload_bytes"] > 0
    assert "exe" in body["refused_extensions"]
    assert body["folders"], "the seed builds a folder tree"
    # Counts come from one GROUP BY rather than from the denormalised columns,
    # which are a second description of the same thing.
    assert all("file_count" in folder for folder in body["folders"])


@pytest.mark.database
def test_an_upload_is_two_phases_and_the_second_one_checks(client, monkeypatch):
    """The API cannot see a presigned upload, so it verifies with `stat`.

    A confirmation that trusts the caller produces a file list full of rows
    with nothing behind them — worse than an upload that visibly failed.
    """
    headers = _authenticate(monkeypatch)
    begun = client.post(
        FILES, json={"name": f"never-{uuid4().hex[:6]}.txt", "size_bytes": 10},
        headers=headers,
    ).get_json()

    assert begun["file"]["status"] == "UPLOADING"
    assert begun["upload"]["method"] == "PUT"
    assert begun["upload"]["expires_in"] > 0

    # Confirm without ever uploading: refused, and the file stays visible as
    # what it is rather than becoming a lie.
    refused = client.post(f"{FILES}/{begun['file']['id']}/confirm", headers=headers)
    assert refused.status_code == 409
    assert "retried" in refused.get_json()["message"]

    client.delete(f"{FILES}/{begun['file']['id']}", headers=headers)


@pytest.mark.database
def test_the_key_is_generated_and_carries_nothing_the_client_chose(client, monkeypatch):
    """A key built from a name is a key somebody can aim at another object."""
    headers = _authenticate(monkeypatch)
    begun = client.post(
        FILES,
        json={"name": "../../etc/passwd.txt", "size_bytes": 10},
        headers=headers,
    ).get_json()

    # The name is kept as metadata; the key is a UUID under a generated path.
    assert begun["file"]["name"] == "../../etc/passwd.txt"
    assert ".." not in begun["upload"]["url"]
    assert "passwd" not in begun["upload"]["url"]

    client.delete(f"{FILES}/{begun['file']['id']}", headers=headers)


@pytest.mark.database
def test_a_refused_extension_never_gets_a_url(client, monkeypatch):
    response = client.post(
        FILES, json={"name": "payload.sh", "size_bytes": 10}, headers=_authenticate(monkeypatch)
    )
    assert response.status_code == 400
    assert response.get_json()["details"]["extension"] == "sh"


@pytest.mark.database
def test_the_bytes_go_to_storage_and_come_back_unchanged(client, uploaded):
    """The whole point: the browser uploads past the API and downloads past it."""
    stored, body, headers = uploaded

    assert stored["status"] == "READY"
    # The size the *store* reported, not the number the client claimed.
    assert stored["size_bytes"] == len(body)
    assert stored["checksum"]

    signed = client.get(f"{FILES}/{stored['id']}", headers=headers).get_json()
    assert signed["download"]["method"] == "GET"

    with urllib.request.urlopen(signed["download"]["url"], timeout=10) as response:
        assert response.read() == body


@pytest.mark.database
def test_asking_to_download_is_recorded(client, uploaded):
    stored, _body, headers = uploaded
    before = stored["download_count"]

    after = client.get(f"{FILES}/{stored['id']}", headers=headers).get_json()
    assert after["file"]["download_count"] == before + 1
