"""A person's own page, and a colleague's (§40, §41): profile access."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.profile_support import MINE, _authenticate, _someone_else  # noqa: F401


def test_a_profile_needs_a_bearer_token(client):
    assert client.get(MINE).status_code == 401
    assert client.get(f"{MINE}/{uuid4()}").status_code == 401


@pytest.mark.database
def test_your_own_page_needs_no_permission(client, monkeypatch):
    # A viewer holds `records.view` and little else. The page about them is
    # theirs to read, the same way `/settings/security` is (§41).
    headers = _authenticate(monkeypatch, "user", "viewer")
    response = client.get(MINE, headers=headers)

    assert response.status_code == 200
    body = response.get_json()
    assert body["is_me"] is True
    # Their own contact details and their own access, without `users.view`.
    assert body["visibility"] == {"contact": True, "access": True, "activity": True}
    assert body["user"]["email"]
    assert body["access"] is not None


@pytest.mark.database
def test_it_explains_why_the_reader_can_do_what_they_can(client, monkeypatch):
    """The question the page exists to answer.

    Role *plus* groups and the effective set, computed by the same function
    `/admin/users/:id` uses — so a reader looking at themselves and an
    administrator looking at them are told the same thing.
    """
    headers = _authenticate(monkeypatch)
    body = client.get(MINE, headers=headers).get_json()

    access = body["access"]
    assert "records.view" in access["effective"]
    assert access["effective_labels"]
    # The surprising half is named separately: granted by a group rather than
    # by the role.
    assert set(access["from_groups_only"]) <= set(access["effective"])

    # And it is the administrator's own answer, not a second opinion.
    from src.core.data.db import session_scope
    from src.services.people import users

    with session_scope() as session:
        person = users.load_person(session, body["user"]["id"])
        assert users.access_of(person) == access


@pytest.mark.database
def test_a_colleague_sees_the_business_card_and_not_the_rest(client, monkeypatch):
    """What a reader without `users.view` is told about somebody else.

    Nothing that is not already on `/admin/users`, which every persona can
    read — and the withholding is *published*, so the page names the absence
    instead of drawing an empty panel (§76).
    """
    headers = _authenticate(monkeypatch, "user", "viewer")
    mine = client.get(MINE, headers=headers).get_json()

    # The viewer role holds `users.view` in this realm, so the permission has
    # to be removed to test the reader who does not.
    monkeypatch.setattr("src.core.auth.users.permissions_for", lambda *_: {"records.view"})
    other = _authenticate(monkeypatch, "manager", "manager")
    identifier = mine["user"]["id"]
    body = client.get(f"{MINE}/{identifier}", headers=other).get_json()

    assert body["is_me"] is False
    assert body["visibility"] == {"contact": False, "access": False, "activity": False}
    # A name and a role: what appears on a business card.
    assert body["user"]["full_name"]
    assert body["role"]["name"]
    # And not the rest. Absent rather than blank, so a client cannot render an
    # empty string as though it were the person's address.
    assert "email" not in body["user"]
    assert "phone" not in body["user"]
    assert body["access"] is None
    assert body["groups"] == []
    assert "recent_activity" not in body


@pytest.mark.database
def test_a_reader_with_users_view_sees_the_access_breakdown(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    mine = client.get(MINE, headers=headers).get_json()
    identifier = _someone_else(client, headers, mine_id=mine["user"]["id"])

    body = client.get(f"{MINE}/{identifier}", headers=headers).get_json()
    assert body["is_me"] is False
    assert body["visibility"]["contact"] is True
    assert body["visibility"]["access"] is True
    assert body["access"]["effective"]
