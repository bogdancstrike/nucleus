"""A person's own page, and a colleague's (§40, §41): profile person."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.services.people import profile as service
from tests.profile_support import MINE, _authenticate, _someone_else  # noqa: F401


@pytest.mark.database
def test_the_activity_trail_of_another_person_needs_audit_view(client, monkeypatch):
    """A per-person list of everything somebody did is the audit log.

    `users.view` gets a colleague's access; it does not get their trail. This
    is asserted with a persona holding one and not the other, because the
    distinction is the only thing standing between a directory and
    surveillance.
    """
    headers = _authenticate(monkeypatch)
    mine = client.get(MINE, headers=headers).get_json()
    identifier = _someone_else(client, headers, mine_id=mine["user"]["id"])

    monkeypatch.setattr(
        "src.core.auth.users.permissions_for", lambda *_: {"records.view", "users.view"}
    )
    body = client.get(f"{MINE}/{identifier}", headers=headers).get_json()
    assert body["visibility"]["activity"] is False
    assert "recent_activity" not in body

    monkeypatch.setattr(
        "src.core.auth.users.permissions_for",
        lambda *_: {"records.view", "users.view", "audit.view"},
    )
    allowed = client.get(f"{MINE}/{identifier}", headers=headers).get_json()
    assert allowed["visibility"]["activity"] is True
    assert isinstance(allowed["recent_activity"], list)


@pytest.mark.database
def test_a_person_who_does_not_exist_is_a_404(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    assert client.get(f"{MINE}/{uuid4()}", headers=headers).status_code == 404


@pytest.mark.database
def test_the_headline_counts_link_to_the_rows_behind_them(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = client.get(MINE, headers=headers).get_json()

    keyed = {stat["key"]: stat for stat in body["stats"]}
    assert set(keyed) == {
        "open_tasks", "done_tasks", "open_tickets", "resolved_tickets", "projects",
    }
    # A number nobody can open is a number nobody can check (§44).
    for stat in body["stats"]:
        assert stat["link"].startswith("/")
        assert body["user"]["id"] in stat["link"]
        assert isinstance(stat["value"], int)


@pytest.mark.database
def test_every_week_and_every_hour_has_a_bucket(client, monkeypatch):
    """A chart drawn only where there is data reports a quiet week as no week.

    The throughput bars and the heatmap cells are both dense, so the reader
    can tell "nothing happened on Sunday" from "Sunday is not shown".
    """
    headers = _authenticate(monkeypatch)
    body = client.get(MINE, headers=headers).get_json()

    assert len(body["throughput"]) == service.THROUGHPUT_WEEKS + 1
    assert all(point["value"] >= 0 for point in body["throughput"])
    # Monday-based and in order, which is what makes it line up with
    # `date_trunc('week')` and with every calendar in the product.
    buckets = [point["bucket"] for point in body["throughput"]]
    assert buckets == sorted(buckets)

    assert len(body["heatmap"]) == 7 * 24
    assert {cell["day"] for cell in body["heatmap"]} == set(range(7))
    assert {cell["hour"] for cell in body["heatmap"]} == set(range(24))


@pytest.mark.database
def test_what_they_work_on_is_ordered_and_capped(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = client.get(MINE, headers=headers).get_json()

    touches = body["touches"]
    assert len(touches) <= service.TOUCH_LIMIT
    # Most first: a chart of record types read in database order tells the
    # reader nothing about which they spend their time on.
    assert [entry["value"] for entry in touches] == sorted(
        (entry["value"] for entry in touches), reverse=True
    )
