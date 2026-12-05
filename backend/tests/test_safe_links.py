"""Stored links are rendered for other people, so only safe ones are stored."""

from __future__ import annotations

import pytest

from src.core.utils.cleaners import safe_link
from src.core.http.errors import ValidationError
from tests.personas import PREFIX, as_each


@pytest.mark.parametrize("link", [
    "/records/ticket/1", "https://example.com/x?y=1", "http://example.com", "",
])
def test_a_safe_link_passes(link):
    assert safe_link(link) == link


@pytest.mark.parametrize("link", [
    "javascript:alert(document.domain)", " JavaScript:alert(1)", "data:text/html,<script>x</script>",
    "//evil.example/x", "/\\evil.example", "vbscript:x", "https://", "mailto:x@example.com",
    "data:image/png;base64,AAAA",  # an image, but not where an image is asked for
])
def test_an_unsafe_link_is_refused(link):
    with pytest.raises(ValidationError):
        safe_link(link)


def test_an_avatar_may_be_an_inline_image():
    assert safe_link("data:image/svg+xml;charset=utf-8,%3Csvg%3E", images=True)


@pytest.mark.database
def test_an_announcement_link_cannot_be_a_script(client, monkeypatch):
    headers = as_each(monkeypatch)
    answer = client.post(f"{PREFIX}/api/announcements", headers=headers("manager"), json={
        "title": "Click me", "body": "x", "link": "javascript:alert(document.domain)"})
    assert answer.status_code == 400


@pytest.mark.database
def test_an_avatar_cannot_be_a_script(client, monkeypatch):
    headers = as_each(monkeypatch)
    answer = client.put(f"{PREFIX}/api/me", headers=headers("user"),
                        json={"user": {"avatar_url": "javascript:alert(1)"}})
    assert answer.status_code == 400, answer.get_json()
