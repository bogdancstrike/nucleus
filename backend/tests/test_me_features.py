"""The signed-in user's platform profile and preferences (§40, §58): me features."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.me_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_the_profile_says_which_features_are_on_for_this_reader(client, monkeypatch):
    """A flag nothing reads is a switch wired to nothing (§27).

    The profile carries the *features* this reader has beside the permissions
    they hold, computed with the same `is_on` the flags screen reports
    `on_for_me` with — because a second implementation of a rollout rule in
    the browser is how "it says it is on and I do not have it" becomes
    unanswerable.
    """
    headers = _authenticate(monkeypatch, "admin", "administrator")
    profile = client.get(f"{PREFIX}/api/me", headers=headers).get_json()

    features = profile["features"]
    assert isinstance(features, dict)
    assert all(isinstance(value, bool) for value in features.values())

    # And it agrees with the flags screen, which is the whole point of them
    # sharing a function — *every* flag, on or off, because a client holding
    # only the enabled ones cannot tell a flag that was switched off from one
    # that was never created, and a page gated on the second disappears.
    flags = client.get(f"{PREFIX}/admin/flags", headers=headers).get_json()
    assert set(features) == {row["key"] for row in flags["items"]}
    for row in flags["items"]:
        assert features[row["key"]] == row["on_for_me"], row["key"]


@pytest.mark.database
def test_a_person_may_correct_their_own_details(client, monkeypatch):
    """There was nowhere to change your own job title (§40).

    The profile page displayed it and the only writer was an administrator on
    `/admin/users/:id` — the page the person concerned cannot open. What is
    editable is exactly what a person is the authority on: what they are
    called, how to reach them, what they do, and what clock they keep.
    """
    from src.core.data.db import session_scope
    from src.models.identity import User

    headers = _authenticate(monkeypatch, "user", "viewer")
    with session_scope() as session:
        user = session.scalars(select(User).where(User.email == "user@nucleus.example")).one()
        original = {
            "full_name": user.full_name,
            "job_title": user.job_title,
            "phone": user.phone,
            "timezone": user.timezone,
        }

    try:
        saved = client.put(
            f"{PREFIX}/api/me",
            headers=headers,
            json={"user": {"job_title": "  Support lead  ", "timezone": "Europe/Bucharest"}},
        )
        assert saved.status_code == 200, saved.get_json()
        # The whole profile back, because the client redraws its identity
        # chrome from it — a partial answer leaves the header showing the old
        # name.
        assert saved.get_json()["user"]["job_title"] == "Support lead"
        assert saved.get_json()["user"]["timezone"] == "Europe/Bucharest"

        # An empty string clears a field: "I have no phone number here" is an
        # answer, and refusing it would leave a wrong number in place forever.
        assert (
            client.put(
                f"{PREFIX}/api/me", headers=headers, json={"user": {"phone": ""}}
            ).get_json()["user"]["phone"]
            is None
        )

        # But not the name, which every list, avatar and mention renders.
        blank = client.put(f"{PREFIX}/api/me", headers=headers, json={"user": {"full_name": " "}})
        assert blank.status_code == 400
        assert blank.get_json()["details"]["field"] == "user.full_name"

        # And nothing that is somebody else's decision about you, or the
        # platform's own record of you.
        for field in ("email", "status", "role_id", "department_id"):
            refused = client.put(
                f"{PREFIX}/api/me", headers=headers, json={"user": {field: "x"}}
            )
            assert refused.status_code == 400, field
            assert refused.get_json()["details"]["field"] == f"user.{field}"
    finally:
        with session_scope() as session:
            user = session.scalars(select(User).where(User.email == "user@nucleus.example")).one()
            for key, value in original.items():
                setattr(user, key, value)
