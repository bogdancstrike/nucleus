"""Where the bytes live (§20, §29, §30): storage local."""

from __future__ import annotations

import pytest

from src.core.http.errors import ValidationError


@pytest.mark.parametrize(("name", "inline", "expected"), [
    ("photo.png", True, ("inline", "image/png")),
    ("photo.png", False, ("attachment", "image/png")),
    ("report.pdf", True, ("inline", "application/pdf")),
    ("page.html", True, ("attachment", "application/octet-stream")),
    ("drawing.svg", True, ("attachment", "application/octet-stream")),
    ("page.xhtml", True, ("attachment", "application/octet-stream")),
    ("mystery.weird", True, ("attachment", "application/octet-stream")),
    ("noextension", True, ("attachment", "application/octet-stream")),
])
def test_only_plain_media_is_ever_shown_in_place(name, inline, expected):
    from src.core.files.storage import presentation

    assert presentation(name, inline) == expected


def test_a_presigned_download_overrides_the_stored_type():
    """An object stored as text/html is served as a download from MinIO too."""
    from urllib.parse import parse_qs, urlparse

    from src.core.files.storage import ObjectStorage

    store = ObjectStorage(
        endpoint="http://127.0.0.1:1", bucket="b", access_key="a", secret_key="s",
        region="us-east-1", public_endpoint="http://127.0.0.1:1",
    )
    query = parse_qs(urlparse(store.download_url("files/x.html", filename="x.html", inline=True).url).query)
    assert query["response-content-type"] == ["application/octet-stream"]
    assert query["response-content-disposition"][0].startswith("attachment")
    shown = parse_qs(urlparse(store.download_url("files/a.png", inline=True).url).query)
    assert shown["response-content-type"] == ["image/png"]
    assert shown["response-content-disposition"] == ["inline"]


def test_the_local_store_will_not_resolve_a_sibling_directory(tmp_path):
    from src.core.http.errors import ValidationError
    from src.core.files.storage import LocalStorage

    store = LocalStorage(str(tmp_path / "storage"), secret="s", prefix="/platform")
    (tmp_path / "storage2").mkdir()
    with pytest.raises(ValidationError):
        store.get("../storage2/secret")
