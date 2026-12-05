"""Roles and the permission matrix (§13): roles permissions."""

from __future__ import annotations

import pytest

from tests.roles_support import PREFIX, _authenticate, restore_roles  # noqa: F401


@pytest.mark.database
def test_an_edit_is_audited_with_the_permissions_it_moved(client, monkeypatch, restore_roles):
    headers = _authenticate(monkeypatch)

    client.put(
        f"{PREFIX}/admin/roles/VIEWER",
        headers=headers,
        json={"permissions": ["records.view", "reports.view"]},
    )

    ledger = client.get(
        f"{PREFIX}/admin/audit?action=PERMISSION_CHANGE&resource_type=role&page_size=5",
        headers=headers,
    ).get_json()

    assert ledger["total"] >= 1
    entry = client.get(
        f"{PREFIX}/admin/audit/{ledger['items'][0]['id']}", headers=headers
    ).get_json()
    changed = {change["field"] for change in entry["changes"]}
    assert "permissions" in changed


@pytest.mark.database
def test_you_cannot_lock_yourself_out_of_the_screen_you_are_using(
    client, monkeypatch, restore_roles
):
    # The change that cannot be undone from inside the application: the screen
    # that would undo it is the one you have just closed to yourself.
    headers = _authenticate(monkeypatch)

    refused = client.put(
        f"{PREFIX}/admin/roles/ADMINISTRATOR",
        headers=headers,
        json={"permissions": ["records.view"]},
    )

    assert refused.status_code == 409
    assert "roles.manage" in refused.get_json()["details"]["would_remove"]
    # And nothing moved.
    body = client.get(f"{PREFIX}/admin/roles", headers=headers).get_json()
    admin_role = next(item for item in body["items"] if item["code"] == "ADMINISTRATOR")
    assert "roles.manage" in admin_role["permissions"]


@pytest.mark.database
def test_a_permission_nothing_checks_for_cannot_be_granted(client, monkeypatch, restore_roles):
    # A role granting `reports.publish` when no endpoint requires it reads on
    # the matrix as a capability its holders do not have.
    response = client.put(
        f"{PREFIX}/admin/roles/VIEWER",
        headers=_authenticate(monkeypatch),
        json={"permissions": ["records.view", "reports.publish"]},
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["permissions"] == ["reports.publish"]


@pytest.mark.database
def test_an_unknown_role_and_a_malformed_body_are_client_errors(
    client, monkeypatch, restore_roles
):
    headers = _authenticate(monkeypatch)

    missing = client.put(f"{PREFIX}/admin/roles/WIZARD", headers=headers, json={"name": "Wizard"})
    malformed = client.put(
        f"{PREFIX}/admin/roles/VIEWER", headers=headers, json={"permissions": "records.view"}
    )
    blank = client.put(f"{PREFIX}/admin/roles/VIEWER", headers=headers, json={"name": "  "})

    assert missing.status_code == 404
    assert malformed.status_code == 400
    assert blank.status_code == 400


@pytest.mark.database
def test_renaming_a_role_leaves_its_permissions_alone(client, monkeypatch, restore_roles):
    headers = _authenticate(monkeypatch)
    before = client.get(f"{PREFIX}/admin/roles", headers=headers).get_json()
    viewer = next(item for item in before["items"] if item["code"] == "VIEWER")

    renamed = client.put(
        f"{PREFIX}/admin/roles/VIEWER", headers=headers, json={"name": "Read-only"}
    ).get_json()

    assert renamed["name"] == "Read-only"
    assert renamed["permissions"] == viewer["permissions"]
