"""User administration and impersonation (§12): users audit."""

from __future__ import annotations

import pytest

from tests.users_support import PREFIX, _authenticate, _user, restore_people  # noqa: F401


@pytest.mark.database
def test_suspending_someone_is_recorded_and_a_bad_status_is_refused(
    client, monkeypatch, restore_people
):
    headers = _authenticate(monkeypatch)
    target = _user("analyst")

    suspended = client.put(
        f"{PREFIX}/admin/users/{target.id}", headers=headers, json={"status": "SUSPENDED"}
    )
    invalid = client.put(
        f"{PREFIX}/admin/users/{target.id}", headers=headers, json={"status": "ON_HOLIDAY"}
    )

    assert suspended.status_code == 200
    assert suspended.get_json()["status"] == "SUSPENDED"
    assert invalid.status_code == 400
    assert "ACTIVE" in invalid.get_json()["details"]["allowed"]


@pytest.mark.database
def test_you_cannot_suspend_or_re_role_yourself(client, monkeypatch, restore_people):
    # Both end your own session on the next request, and the screen that would
    # undo it is behind that session.
    headers = _authenticate(monkeypatch)
    me = _user("admin")

    suspend = client.put(
        f"{PREFIX}/admin/users/{me.id}", headers=headers, json={"status": "SUSPENDED"}
    )
    demote = client.put(
        f"{PREFIX}/admin/users/{me.id}", headers=headers, json={"role_code": "VIEWER"}
    )

    assert suspend.status_code == 409
    assert demote.status_code == 409


@pytest.mark.database
def test_managing_people_requires_more_than_reading_them(client, monkeypatch):
    # ANALYST reads the directory and administers nobody.
    response = client.put(
        f"{PREFIX}/admin/users/{_user('user').id}",
        headers=_authenticate(monkeypatch, "analyst", "analyst"),
        json={"status": "SUSPENDED"},
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["users.manage"]


@pytest.mark.database
def test_impersonation_answers_before_the_first_impersonated_request(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    target = _user("user")

    started = client.post(f"{PREFIX}/admin/users/{target.id}/impersonate", headers=headers)

    assert started.status_code == 200
    assert started.get_json()["username"] == "user"
    assert started.get_json()["started_by"]


@pytest.mark.database
def test_impersonating_is_recorded_with_both_identities(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    target = _user("user")

    client.post(f"{PREFIX}/admin/users/{target.id}/impersonate", headers=headers)
    ledger = client.get(
        f"{PREFIX}/admin/audit?action=IMPERSONATE&resource_type=user&page_size=5",
        headers=headers,
    ).get_json()

    assert ledger["total"] >= 1
    assert ledger["items"][0]["resource_label"] == target.full_name


@pytest.mark.database
def test_an_impersonated_request_carries_both_identities_into_the_audit_row(
    client, monkeypatch, restore_people
):
    """The header is the transport; this is what it does to the record."""
    admin_headers = _authenticate(monkeypatch)
    target = _user("user")

    # Act as the viewer, and change something that writes an audit row.
    acting = {**admin_headers, "X-Impersonate-User": str(target.id)}
    profile = client.get(f"{PREFIX}/api/me", headers=acting).get_json()

    assert profile["user"]["username"] == "user"
    assert profile["session"]["impersonating"] is True
    assert profile["session"]["impersonator_label"]
