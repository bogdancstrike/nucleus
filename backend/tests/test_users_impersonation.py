"""User administration and impersonation (§12): users impersonation."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.users_support import (  # noqa: F401
    PREFIX,
    _authenticate,
    _user,
    manager_may_impersonate,
    restore_people,
)


@pytest.mark.database
def test_you_cannot_act_as_somebody_with_more_access_than_you(
    client, monkeypatch, manager_may_impersonate
):
    # Privilege escalation wearing a costume: it would let a manager reach the
    # administration area through a feature built for support.
    headers = _authenticate(monkeypatch, "manager", "manager")
    administrator = _user("admin")
    viewer = _user("user")

    refused = client.post(
        f"{PREFIX}/admin/users/{administrator.id}/impersonate", headers=headers
    )
    allowed = client.post(f"{PREFIX}/admin/users/{viewer.id}/impersonate", headers=headers)

    assert refused.status_code == 409
    assert "more access" in refused.get_json()["message"]
    # Downwards is fine: that is what the feature is for.
    assert allowed.status_code == 200


@pytest.mark.database
def test_a_suspended_account_and_yourself_cannot_be_impersonated(
    client, monkeypatch, restore_people
):
    headers = _authenticate(monkeypatch)
    target = _user("analyst")
    client.put(f"{PREFIX}/admin/users/{target.id}", headers=headers, json={"status": "SUSPENDED"})

    suspended = client.post(f"{PREFIX}/admin/users/{target.id}/impersonate", headers=headers)
    yourself = client.post(
        f"{PREFIX}/admin/users/{_user('admin').id}/impersonate", headers=headers
    )

    assert suspended.status_code == 409
    assert "suspended" in suspended.get_json()["message"]
    assert yourself.status_code == 409


@pytest.mark.database
def test_impersonation_needs_its_own_permission(client, monkeypatch):
    # MANAGER may administer people and may not become one of them.
    from src.core.auth import ROLE_DEFAULTS

    assert "users.impersonate" not in ROLE_DEFAULTS["MANAGER"]["permissions"]

    response = client.post(
        f"{PREFIX}/admin/users/{_user('user').id}/impersonate",
        headers=_authenticate(monkeypatch, "manager", "manager"),
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["users.impersonate"]


@pytest.mark.database
def test_a_missing_person_is_a_404(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    assert client.get(f"{PREFIX}/admin/users/{uuid4()}", headers=headers).status_code == 404
    assert client.put(
        f"{PREFIX}/admin/users/{uuid4()}", headers=headers, json={"status": "ACTIVE"}
    ).status_code == 404
