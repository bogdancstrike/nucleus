"""Announcements: announcements authoring."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.core.utils.clock import iso, now
from tests.announcements_support import DRAFTS, FEED, PREFIX, _authenticate, _notice  # noqa: F401


def test_a_category_nobody_has_used_is_still_offered_at_zero():
    """The zero-fill, asserted without a database.

    This used to be checked through the endpoint — "some category in the
    response has a count of nought" — which is a claim about the *seed*, not
    about the code: the day the demo gained a notice in all five categories the
    test failed and nothing was wrong. The behaviour it meant to pin lives in
    one line of `_category_counts`, and that is what this reads.
    """
    from uuid import uuid4

    from src.services.collaboration.announcements import CATEGORIES, _category_counts

    class _Session:
        """Just enough of a session: the function runs one grouped count."""

        def execute(self, _statement):
            class _Result:
                # One category in use, out of five.
                def all(self):
                    return [("RELEASE", 3)]

            return _Result()

    class _Principal:
        """And just enough of a caller for the audience clause to build."""

        organization_id = uuid4()
        user_id = uuid4()
        role_code = "ADMINISTRATOR"

    counts = _category_counts(_Session(), _Principal(), now())

    assert [key for key, _, _ in counts] == [key for key, _ in CATEGORIES]
    assert dict((key, count) for key, _, count in counts)["RELEASE"] == 3
    # The other four are offered rather than dropped, at nought.
    assert sorted(count for _, _, count in counts) == [0, 0, 0, 0, 3]


@pytest.mark.database
def test_a_window_that_closes_before_it_opens_is_refused(client, monkeypatch):
    """It would fail silently otherwise: the list simply never matches it."""
    headers = _authenticate(monkeypatch)
    moment = now()
    response = client.post(
        FEED,
        json={
            "title": "Impossible",
            "publish_at": iso(moment + timedelta(days=2)),
            "expires_at": iso(moment + timedelta(days=1)),
        },
        headers=headers,
    )
    assert response.status_code == 400
    assert "expire before it is published" in response.get_json()["message"]


@pytest.mark.database
def test_an_audience_that_is_not_a_role_is_refused(client, monkeypatch):
    """`MANAGERS` is not a role code — `MANAGER` is — and a notice addressed to
    it reaches nobody, silently."""
    headers = _authenticate(monkeypatch)
    response = client.post(
        FEED, json={"title": "Typo", "audience_roles": ["MANAGERS"]}, headers=headers
    )
    assert response.status_code == 400
    assert "MANAGERS" in response.get_data(as_text=True)


@pytest.mark.database
def test_the_authors_list_shows_every_state_and_needs_the_permission(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    _notice(client, headers, title="A draft", status="DRAFT", publish_at=None)

    body = client.get(DRAFTS, headers=headers).get_json()
    assert "A draft" in [item["title"] for item in body["items"]]
    # And how far each one reached, which is the author's question.
    assert all("reach" in item for item in body["items"])

    viewer = _authenticate(monkeypatch, "user", "viewer")
    assert client.get(DRAFTS, headers=viewer).status_code == 403


@pytest.mark.database
def test_withdrawing_one_is_soft_and_audited(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    notice = _notice(client, headers, title="Withdrawn")

    assert client.delete(f"{FEED}/{notice['id']}", headers=headers).status_code == 200
    assert client.get(f"{FEED}/{notice['id']}", headers=headers).status_code == 404

    # A notice people remember receiving has to stay pointable-at (§21).
    trail = client.get(
        f"{PREFIX}/admin/audit?resource_type=announcement", headers=headers
    ).get_json()
    assert any(item["action"] == "DELETE" for item in trail["items"])
