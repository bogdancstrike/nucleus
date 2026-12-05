"""Announcements: announcements audience."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.core.utils.clock import iso, now
from tests.announcements_support import FEED, _authenticate, _notice  # noqa: F401


def test_the_feed_needs_a_bearer_token(client):
    assert client.get(FEED).status_code == 401
    assert client.post(FEED, json={"title": "x"}).status_code == 401


@pytest.mark.database
def test_writing_one_is_a_privilege_and_reading_one_is_not(client, monkeypatch):
    """A notice is addressed to everybody by definition, so reading it is not a
    privilege. Publishing one is a broadcast, and that is.

    Marked `database` although the refusal happens before any *query* of this
    module's: building a principal reads the user's row, so every
    authenticated endpoint needs one.
    """
    viewer = _authenticate(monkeypatch, "user", "viewer")
    refused = client.post(FEED, json={"title": "Not yours"}, headers=viewer)
    assert refused.status_code == 403
    assert "announcements.manage" in refused.get_data(as_text=True)


@pytest.mark.database
def test_a_viewer_reads_the_notices_addressed_to_them(client, monkeypatch):
    viewer = _authenticate(monkeypatch, "user", "viewer")
    assert client.get(FEED, headers=viewer).status_code == 200


@pytest.mark.database
def test_live_is_computed_rather_than_swept(client, monkeypatch):
    """A status swept to EXPIRED by a job is wrong between sweeps — and the
    sweep is exactly the thing nobody notices has stopped."""
    headers = _authenticate(monkeypatch)
    moment = now()

    live = _notice(client, headers, title="Live now")
    past = _notice(
        client, headers, title="Ran out",
        publish_at=iso(moment - timedelta(days=30)),
        expires_at=iso(moment - timedelta(days=1)),
    )
    ahead = _notice(
        client, headers, title="Not yet", status="SCHEDULED",
        publish_at=iso(moment + timedelta(days=3)),
    )

    # All three are stored with a status that is *not* "expired": the
    # difference is derived from the window on every read.
    assert live["is_live"] and not live["is_expired"]
    assert past["status"] == "PUBLISHED" and past["is_expired"] and not past["is_live"]
    assert ahead["is_scheduled"] and not ahead["is_live"]

    # Matched by id, not by title: the noticeboard is a shared, paginated
    # list, and a test that reads page one is a test that passes only while
    # the database is small.
    def listed(**params) -> set[str]:
        query = "&".join(f"{key}={value}" for key, value in params.items())
        body = client.get(f"{FEED}?page_size=200&{query}", headers=headers).get_json()
        return {item["id"] for item in body["items"]}

    current = listed()
    assert live["id"] in current
    assert past["id"] not in current
    assert ahead["id"] not in current

    # And history is retrievable without being shown every morning.
    history = listed(include_expired="true")
    assert past["id"] in history
    # Never a draft, though: that is its author's business.
    body = client.get(f"{FEED}?page_size=200&include_expired=true", headers=headers).get_json()
    assert all(item["status"] != "DRAFT" for item in body["items"])


@pytest.mark.database
def test_the_audience_is_what_a_reader_is(client, monkeypatch):
    """Addressed by role, so it reaches whoever holds it — including people who
    had not joined when it was written."""
    author = _authenticate(monkeypatch)
    _notice(client, author, title="Managers only", audience_roles=["MANAGER"])
    _notice(client, author, title="Everybody")

    manager = _authenticate(monkeypatch, "manager", "manager")
    seen = [item["title"] for item in client.get(FEED, headers=manager).get_json()["items"]]
    assert "Managers only" in seen
    assert "Everybody" in seen

    viewer = _authenticate(monkeypatch, "user", "viewer")
    theirs = [item["title"] for item in client.get(FEED, headers=viewer).get_json()["items"]]
    assert "Managers only" not in theirs
    assert "Everybody" in theirs


@pytest.mark.database
def test_a_notice_for_another_role_is_not_found_rather_than_forbidden(client, monkeypatch):
    """Telling somebody a notice exists but is not for them is itself a
    disclosure about who is being told what."""
    author = _authenticate(monkeypatch)
    hidden = _notice(client, author, title="Managers only", audience_roles=["MANAGER"])

    viewer = _authenticate(monkeypatch, "user", "viewer")
    response = client.get(f"{FEED}/{hidden['id']}", headers=viewer)
    assert response.status_code == 404
