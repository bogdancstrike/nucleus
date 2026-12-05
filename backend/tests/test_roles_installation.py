"""Roles and the permission matrix (§13): roles installation."""

from __future__ import annotations

import pytest

from tests.roles_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_custom_role_can_be_created_and_removed(client, monkeypatch):
    """The gap this closes: `is_system` had been on the model from the start,
    every screen rendered it, and there was no way to make a role that was not
    one."""
    headers = _authenticate(monkeypatch)

    created = client.post(
        f"{PREFIX}/admin/roles",
        json={
            "code": "AUDITOR_TEST",
            "name": "External auditor",
            "description": "Reads the ledger and the audit trail, writes nothing.",
            "permissions": ["records.view", "audit.view"],
        },
        headers=headers,
    )
    assert created.status_code == 201, created.get_data(as_text=True)
    body = created.get_json()
    assert body["code"] == "AUDITOR_TEST"
    assert set(body["permissions"]) == {"records.view", "audit.view"}
    # Never a system role, whatever was asked for: that flag is what protects
    # the seeded five, and a request that could set it could opt out of the
    # protection.
    assert body["is_system"] is False

    # It is in force immediately — the matrix reads the table, not the seed.
    listing = client.get(f"{PREFIX}/admin/roles", headers=headers).get_json()
    assert "AUDITOR_TEST" in [item["code"] for item in listing["items"]]

    removed = client.delete(f"{PREFIX}/admin/roles/AUDITOR_TEST", headers=headers)
    assert removed.status_code == 200
    assert removed.get_json()["deleted"] is True


@pytest.mark.database
def test_a_created_role_cannot_claim_to_be_a_built_in_one(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.post(
        f"{PREFIX}/admin/roles",
        json={"code": "MANAGER", "name": "Not the real one"},
        headers=headers,
    )
    assert response.status_code == 409
    assert "built-in" in response.get_json()["message"]


@pytest.mark.database
def test_a_role_code_is_an_identifier_and_says_so(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    for code in ("", "a", "has spaces", "sym-bols!"):
        response = client.post(
            f"{PREFIX}/admin/roles", json={"code": code, "name": "x"}, headers=headers
        )
        assert response.status_code == 400, code


@pytest.mark.database
def test_a_created_role_grants_only_permissions_the_code_checks_for(client, monkeypatch):
    """The same rule editing one already follows: a role granting something
    nothing checks reads on the matrix as a capability nobody has."""
    headers = _authenticate(monkeypatch)
    response = client.post(
        f"{PREFIX}/admin/roles",
        json={"code": "MADE_UP_TEST", "name": "Made up", "permissions": ["reports.publish"]},
        headers=headers,
    )
    assert response.status_code == 400
    assert "reports.publish" in response.get_data(as_text=True)


@pytest.mark.database
def test_a_built_in_role_cannot_be_deleted(client, monkeypatch):
    """The seed writes it and `--sync-roles` maintains it, so a deleted one
    comes back on the next deploy — and `permissions_for` reads a row that
    vanished in between."""
    headers = _authenticate(monkeypatch)
    response = client.delete(f"{PREFIX}/admin/roles/VIEWER", headers=headers)
    assert response.status_code == 409
    assert "built-in" in response.get_json()["message"]

    # And it is still there.
    listing = client.get(f"{PREFIX}/admin/roles", headers=headers).get_json()
    assert "VIEWER" in [item["code"] for item in listing["items"]]
