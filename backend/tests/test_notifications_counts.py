"""Notification centre HTTP contract (§17): notifications counts."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.notifications_support import PREFIX, _authenticate, _plant, planted  # noqa: F401


def test_every_notification_endpoint_requires_a_bearer_token(client):
    identifier = uuid4()
    assert client.get(f"{PREFIX}/notifications").status_code == 401
    assert client.get(f"{PREFIX}/notifications/counts").status_code == 401
    assert client.put(f"{PREFIX}/notifications/{identifier}", json={}).status_code == 401
    assert client.delete(f"{PREFIX}/notifications/{identifier}").status_code == 401
    assert client.post(f"{PREFIX}/notifications/read-all", json={}).status_code == 401


@pytest.mark.database
def test_listing_returns_the_callers_own_rows_with_unread_counts(client, monkeypatch, planted):
    _plant(planted, username="admin", count=2, category="APPROVAL")
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/notifications?page_size=100", headers=headers).get_json()

    assert body["total"] >= 2
    assert body["grouped"] is False
    assert body["unread"] >= 2
    assert body["by_category"]["APPROVAL"] >= 2
    titles = {item["title"] for item in body["items"]}
    assert {"notify-test 0", "notify-test 1"}.issubset(titles)
    # Serialised for the reader, not for the ORM: the page renders these
    # directly and a raw UUID or datetime object would reach it as a string of
    # Python repr.
    assert all(isinstance(item["id"], str) for item in body["items"])


@pytest.mark.database
def test_filters_narrow_by_category_severity_and_read_state(client, monkeypatch, planted):
    _plant(planted, username="admin", count=3, category="SECURITY", severity="CRITICAL")
    _plant(planted, username="admin", count=1, category="SECURITY", severity="INFO", is_read=True)
    headers = _authenticate(monkeypatch)

    critical = client.get(
        f"{PREFIX}/notifications?category=SECURITY&severity=CRITICAL&read=unread&page_size=100",
        headers=headers,
    ).get_json()
    read_only = client.get(
        f"{PREFIX}/notifications?category=SECURITY&severity=INFO&read=read&page_size=100",
        headers=headers,
    ).get_json()

    assert critical["total"] >= 3
    assert {item["severity"] for item in critical["items"]} == {"CRITICAL"}
    assert all(item["is_read"] is False for item in critical["items"])
    assert all(item["is_read"] is True for item in read_only["items"])


@pytest.mark.database
def test_grouping_collapses_a_group_key_into_one_row_that_counts_the_rest(
    client, monkeypatch, planted
):
    key = f"notify-test:group-{uuid4()}"
    _plant(planted, username="admin", count=5, group_key=key)
    headers = _authenticate(monkeypatch)

    grouped = client.get(
        f"{PREFIX}/notifications?group=true&group_key={key}", headers=headers
    ).get_json()
    flat = client.get(f"{PREFIX}/notifications?group_key={key}", headers=headers).get_json()

    assert flat["total"] == 5
    # Five rows, one line — the whole point of the grouped view.
    assert grouped["total"] == 1
    assert grouped["grouped"] is True
    assert len(grouped["items"]) == 1
    assert grouped["items"][0]["group_count"] == 5
    assert grouped["items"][0]["group_unread"] == 5


@pytest.mark.database
def test_a_row_without_a_group_key_stays_visible_in_the_grouped_view(
    client, monkeypatch, planted
):
    # Falling back to the id means a one-of-a-kind notice is its own group,
    # rather than disappearing into a single "ungrouped" pile.
    created = _plant(planted, username="admin", count=2, group_key=None)
    headers = _authenticate(monkeypatch)

    grouped = client.get(
        f"{PREFIX}/notifications?group=true&page_size=100", headers=headers
    ).get_json()

    listed = {item["id"] for item in grouped["items"]}
    assert {str(identifier) for identifier in created}.issubset(listed)


@pytest.mark.database
def test_marking_one_read_and_unread_round_trips(client, monkeypatch, planted):
    identifier = _plant(planted, username="admin", count=1)[0]
    headers = _authenticate(monkeypatch)

    read = client.put(f"{PREFIX}/notifications/{identifier}", headers=headers, json={})
    unread = client.put(
        f"{PREFIX}/notifications/{identifier}", headers=headers, json={"is_read": False}
    )

    assert read.status_code == 200
    assert read.get_json()["is_read"] is True
    assert read.get_json()["read_at"] is not None
    assert unread.get_json()["is_read"] is False
    assert unread.get_json()["read_at"] is None
