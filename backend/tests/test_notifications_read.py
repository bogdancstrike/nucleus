"""Notification centre HTTP contract (§17): notifications read."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.notifications_support import PREFIX, _authenticate, _plant, planted  # noqa: F401


@pytest.mark.database
def test_mark_all_read_can_be_scoped_to_one_collapsed_group(client, monkeypatch, planted):
    key = f"notify-test:dismiss-{uuid4()}"
    _plant(planted, username="admin", count=4, group_key=key)
    _plant(planted, username="admin", count=2, category="REPORT")
    headers = _authenticate(monkeypatch)

    marked = client.post(
        f"{PREFIX}/notifications/read-all", headers=headers, json={"group_key": key}
    )

    assert marked.status_code == 200
    assert marked.get_json()["marked"] == 4
    remaining = client.get(
        f"{PREFIX}/notifications?group_key={key}&read=unread", headers=headers
    ).get_json()
    assert remaining["total"] == 0
    # The rows outside the group are untouched — a scoped dismiss that quietly
    # clears the whole centre is worse than one that does nothing.
    others = client.get(
        f"{PREFIX}/notifications?category=REPORT&read=unread&page_size=100", headers=headers
    ).get_json()
    assert others["total"] >= 2


@pytest.mark.database
def test_a_notification_belonging_to_someone_else_is_invisible_and_unreachable(
    client, monkeypatch, planted
):
    # §17's acceptance criterion, asserted rather than inspected: the id is
    # never enough on its own.
    identifier = _plant(planted, username="manager", count=1, title="notify-test private")[0]
    headers = _authenticate(monkeypatch, "user", "viewer")

    listed = client.get(f"{PREFIX}/notifications?page_size=200", headers=headers).get_json()
    fetched = client.put(f"{PREFIX}/notifications/{identifier}", headers=headers, json={})
    removed = client.delete(f"{PREFIX}/notifications/{identifier}", headers=headers)

    assert str(identifier) not in {item["id"] for item in listed["items"]}
    assert fetched.status_code == 404
    assert removed.status_code == 404


@pytest.mark.database
def test_a_missing_notification_is_a_404_and_a_malformed_id_is_a_400(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    missing = client.put(f"{PREFIX}/notifications/{uuid4()}", headers=headers, json={})
    # The typed route converter refuses to match a non-UUID at all, so the
    # string never reaches a handler and never reaches SQL. Which 4xx the
    # router settles on is its business; what matters is that
    # `invalid input syntax for type uuid` is not a 500 in the logs.
    malformed = client.put(f"{PREFIX}/notifications/not-a-uuid", headers=headers, json={})

    assert missing.status_code == 404
    assert 400 <= malformed.status_code < 500


@pytest.mark.database
def test_invalid_paging_and_read_state_are_client_errors(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    assert client.get(f"{PREFIX}/notifications?page_size=9999", headers=headers).status_code == 400
    assert client.get(f"{PREFIX}/notifications?read=maybe", headers=headers).status_code == 400


@pytest.mark.database
def test_deleting_removes_the_row_from_the_callers_centre(client, monkeypatch, planted):
    identifier = _plant(planted, username="admin", count=1)[0]
    headers = _authenticate(monkeypatch)

    removed = client.delete(f"{PREFIX}/notifications/{identifier}", headers=headers)
    listed = client.get(f"{PREFIX}/notifications?page_size=200", headers=headers).get_json()

    assert removed.status_code == 200
    assert str(identifier) not in {item["id"] for item in listed["items"]}


@pytest.mark.database
def test_counts_answer_the_badge_without_the_list(client, monkeypatch, planted):
    _plant(planted, username="admin", count=3, category="MENTION")
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/notifications/counts", headers=headers).get_json()

    assert body["unread"] >= 3
    assert body["by_category"]["MENTION"] >= 3
    # The centre's digest is counted in SQL too. Deriving "4 critical" from the
    # twenty-five loaded rows would mean "4 critical on this page" — a number
    # that is wrong precisely when there are many.
    assert sum(body["by_severity"].values()) == body["unread"]
    assert body["recent"] >= 3
