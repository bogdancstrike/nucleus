"""The file manager, end to end against real object storage (§20): files objects."""

from __future__ import annotations

import urllib.error
import urllib.request
from uuid import uuid4

import pytest

from tests.files_support import FILES, _authenticate, _put, uploaded  # noqa: F401


@pytest.mark.database
def test_a_preview_is_a_look_and_not_a_download(client, uploaded):
    """`?inline=true` is the same object, framed for showing (§20).

    Two claims in one, and both are about what a number means: the count
    beside a file is how many times it was *taken away*, and a preview that
    incremented it would make it a count of glances. And the URL says
    `inline`, which is the one word that separates a pane from a save dialog.
    """
    stored, _body, headers = uploaded
    before = client.get(f"{FILES}/{stored['id']}", headers=headers).get_json()

    shown = client.get(f"{FILES}/{stored['id']}?inline=true", headers=headers)

    assert shown.status_code == 200
    body = shown.get_json()
    assert body["file"]["download_count"] == before["file"]["download_count"]
    # The disposition rides in the signed URL, so the browser is told by the
    # store rather than by us — which is what keeps the bytes off this process.
    assert "inline" in body["download"]["url"]
    assert "attachment" in before["download"]["url"]


@pytest.mark.database
def test_renaming_and_moving_leaves_the_object_where_it_is(client, uploaded, monkeypatch):
    """A storage key is an address, not a path. Moving bytes to make a tree
    look tidy is a copy and a delete for something no reader ever sees."""
    stored, body, headers = uploaded

    folder = client.post(
        f"{FILES}/folders", json={"name": f"probe-{uuid4().hex[:6]}"}, headers=headers
    ).get_json()

    try:
        moved = client.put(
            f"{FILES}/{stored['id']}",
            json={"name": "renamed.md", "folder_id": folder["id"]},
            headers=headers,
        ).get_json()
        assert moved["name"] == "renamed.md"
        assert moved["folder_id"] == folder["id"]

        # And the bytes are still there, at the address they were written to.
        signed = client.get(f"{FILES}/{stored['id']}", headers=headers).get_json()
        with urllib.request.urlopen(signed["download"]["url"], timeout=10) as response:
            assert response.read() == body
    finally:
        client.put(f"{FILES}/{stored['id']}", json={"folder_id": None}, headers=headers)
        client.delete(f"{FILES}/folders/{folder['id']}", headers=headers)


@pytest.mark.database
def test_deleting_a_file_removes_the_object_too(client, monkeypatch):
    """A row without its bytes is a file somebody will try to download; bytes
    without a row are storage nobody can ever reclaim."""
    from src.core.files import storage

    headers = _authenticate(monkeypatch)
    body = b"# gone\n"
    begun = client.post(
        FILES, json={"name": f"gone-{uuid4().hex[:6]}.md", "size_bytes": len(body)},
        headers=headers,
    ).get_json()

    if _put(begun["upload"]["url"], body, "text/markdown") >= 400:
        pytest.skip("object storage refused the upload; is MinIO running?")
    client.post(f"{FILES}/{begun['file']['id']}/confirm", headers=headers)

    key = None
    with __import__("src.core.data.db", fromlist=["session_scope"]).session_scope() as session:
        from src.models.content import FileObject

        row = session.get(FileObject, begun["file"]["id"])
        key = row.storage_key

    assert storage.for_config().stat(key) is not None
    client.delete(f"{FILES}/{begun['file']['id']}", headers=headers)
    assert storage.for_config().stat(key) is None


@pytest.mark.database
def test_a_folder_is_only_removed_when_it_is_empty(client, uploaded, monkeypatch):
    """A recursive delete of a tree of files is a mistake somebody makes once
    and cannot undo."""
    stored, _body, headers = uploaded
    folder = client.post(
        f"{FILES}/folders", json={"name": f"busy-{uuid4().hex[:6]}"}, headers=headers
    ).get_json()

    try:
        client.put(f"{FILES}/{stored['id']}", json={"folder_id": folder["id"]}, headers=headers)
        refused = client.delete(f"{FILES}/folders/{folder['id']}", headers=headers)
        assert refused.status_code == 409
        assert refused.get_json()["details"]["files"] == 1
    finally:
        client.put(f"{FILES}/{stored['id']}", json={"folder_id": None}, headers=headers)
        assert client.delete(f"{FILES}/folders/{folder['id']}", headers=headers).status_code == 200


@pytest.mark.database
def test_reading_files_does_not_carry_the_right_to_change_them(client, monkeypatch):
    """A viewer reads the library and is told which permission uploading needs."""
    headers = _authenticate(monkeypatch, "user", "viewer")

    tree = client.get(f"{FILES}/tree", headers=headers)
    assert tree.status_code == 200
    assert tree.get_json()["can_manage"] is False

    refused = client.post(FILES, json={"name": "mine.txt", "size_bytes": 4}, headers=headers)
    assert refused.status_code == 403
    assert "files.manage" in str(refused.get_json())
