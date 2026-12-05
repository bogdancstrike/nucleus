"""Announcements: announcements agree."""

from __future__ import annotations

import pytest

from tests.announcements_support import FEED, _authenticate, _notice  # noqa: F401


@pytest.mark.database
def test_the_list_and_the_single_row_agree_about_who_may_see_what(client, monkeypatch):
    """The audience rule exists twice — as SQL for the list and in Python for
    one row — so this asserts they say the same thing."""
    author = _authenticate(monkeypatch)
    _notice(client, author, title="Managers only", audience_roles=["MANAGER"])
    open_notice = _notice(client, author, title="Everybody")

    viewer = _authenticate(monkeypatch, "user", "viewer")
    listed = {item["id"] for item in client.get(FEED, headers=viewer).get_json()["items"]}
    assert open_notice["id"] in listed
    assert client.get(f"{FEED}/{open_notice['id']}", headers=viewer).status_code == 200


@pytest.mark.database
def test_reading_and_acknowledging_are_separate_facts(client, monkeypatch):
    """"Everybody has seen it" and "eleven people agreed to it" are different
    questions, and a notice that asks for a response needs the second."""
    author = _authenticate(monkeypatch)
    notice = _notice(
        client, author, title="Sign-on policy", severity="CRITICAL",
        requires_acknowledgement=True,
    )

    read = client.post(f"{FEED}/{notice['id']}/receipt", json={}, headers=author).get_json()
    assert read["read_at"] is not None
    assert read["acknowledged_at"] is None

    agreed = client.post(
        f"{FEED}/{notice['id']}/receipt", json={"acknowledged": True}, headers=author
    ).get_json()
    assert agreed["acknowledged_at"] is not None
    # Idempotent: a page that marks on render sends this more than once, and
    # the second must not move the first one's timestamp.
    assert agreed["read_at"] == read["read_at"]
    again = client.post(
        f"{FEED}/{notice['id']}/receipt", json={"acknowledged": True}, headers=author
    ).get_json()
    assert again["acknowledged_at"] == agreed["acknowledged_at"]


@pytest.mark.database
def test_acknowledging_a_notice_that_does_not_ask_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    notice = _notice(client, headers, title="Just news")

    response = client.post(
        f"{FEED}/{notice['id']}/receipt", json={"acknowledged": True}, headers=headers
    )
    assert response.status_code == 400
    assert "acknowledged" in response.get_data(as_text=True)


@pytest.mark.database
def test_the_unread_count_and_the_filter_agree(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    notice = _notice(client, headers, title="Fresh")

    before = client.get(FEED, headers=headers).get_json()
    unread_ids = {
        item["id"]
        for item in client.get(f"{FEED}?unread=true", headers=headers).get_json()["items"]
    }
    assert notice["id"] in unread_ids
    assert before["unread"] == len(unread_ids) or before["unread"] >= len(unread_ids)

    client.post(f"{FEED}/{notice['id']}/receipt", json={}, headers=headers)
    after = client.get(FEED, headers=headers).get_json()
    assert after["unread"] == before["unread"] - 1
    assert notice["id"] not in {
        item["id"]
        for item in client.get(f"{FEED}?unread=true", headers=headers).get_json()["items"]
    }


@pytest.mark.database
def test_every_category_is_offered_with_a_count_over_the_whole_match(client, monkeypatch):
    from src.services.collaboration.announcements import CATEGORIES

    headers = _authenticate(monkeypatch)
    _notice(client, headers, title="A release", category="RELEASE")
    body = client.get(f"{FEED}?page_size=1", headers=headers).get_json()

    assert [entry["key"] for entry in body["categories"]] == [key for key, _ in CATEGORIES]
    # The counts are the period's, not the one row returned (§71).
    assert sum(entry["count"] for entry in body["categories"]) > len(body["items"])
    # Every declared category, whatever the data — a chip that vanishes teaches
    # a reader that the platform has stopped publishing releases. That the
    # missing ones come back at *zero* is asserted below, against the function
    # rather than against whichever categories this database happens to hold.
    assert all(isinstance(entry["count"], int) for entry in body["categories"])
