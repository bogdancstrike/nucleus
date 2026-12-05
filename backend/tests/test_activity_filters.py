"""The activity feed (§35, §48): activity filters."""

from __future__ import annotations

import pytest

from tests.activity_support import FEED, PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_an_unknown_filter_is_refused_rather_than_answered_emptily(client, monkeypatch):
    """An empty feed reads as "nothing happened", which is a different and
    wrong answer (§34)."""
    headers = _authenticate(monkeypatch)

    bad_kind = client.get(f"{FEED}?kind=WHATEVER", headers=headers)
    assert bad_kind.status_code == 400
    assert "activity kind" in bad_kind.get_json()["message"]

    bad_dataset = client.get(f"{FEED}?resource_type=unicorn", headers=headers)
    assert bad_dataset.status_code == 400
    assert "unicorn" in bad_dataset.get_data(as_text=True)


@pytest.mark.database
def test_the_feed_is_not_the_audit_ledger_behind_a_lesser_permission(client, monkeypatch):
    """A viewer reads the feed and is refused the ledger (§13).

    This is the whole reason the two are separate endpoints. The feed answers
    "what has been going on" and needs `records.view`; the ledger is evidence
    — who, from which address, with which values before and after — and needs
    `audit.view`, which a viewer does not have. (The per-record *timeline*
    deliberately sits at `records.view` too: reading the history of a record
    you may already read is not reading everything anybody has ever done.)
    """
    headers = _authenticate(monkeypatch, "user", "viewer")

    assert client.get(f"{FEED}?period=all_time", headers=headers).status_code == 200
    assert client.get(f"{PREFIX}/admin/audit", headers=headers).status_code == 403

    # And the feed never carries what the ledger carries, whoever reads it.
    body = client.get(f"{FEED}?period=all_time", headers=headers).get_json()
    for item in body["items"]:
        assert "ip_address" not in item
        assert "state_before" not in item
        assert "user_agent" not in item


@pytest.mark.database
def test_the_default_window_is_recent_rather_than_everything(client, monkeypatch):
    """A feed with no window reads the whole table to answer "what happened",
    which gets slower every day the platform is used."""
    headers = _authenticate(monkeypatch)
    default = client.get(FEED, headers=headers).get_json()
    forever = client.get(f"{FEED}?period=all_time", headers=headers).get_json()

    assert default["period"] == "last_30_days"
    assert default["matched"] <= forever["matched"]
