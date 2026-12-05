"""User administration and impersonation (§12): users access."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from tests.users_support import PREFIX, _authenticate, _user, restore_people  # noqa: F401


def test_user_administration_requires_a_bearer_token(client):
    identifier = uuid4()
    assert client.get(f"{PREFIX}/admin/users").status_code == 401
    assert client.get(f"{PREFIX}/admin/users/{identifier}").status_code == 401
    assert client.post(f"{PREFIX}/admin/users/{identifier}/impersonate").status_code == 401


@pytest.mark.database
def test_the_list_filters_and_facets_in_sql(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    everyone = client.get(f"{PREFIX}/admin/users?page_size=5", headers=headers).get_json()
    viewers = client.get(
        f"{PREFIX}/admin/users?role_code=VIEWER&page_size=200", headers=headers
    ).get_json()

    assert everyone["total"] > 5
    assert len(everyone["items"]) == 5
    # The role lives on another table; it is filterable because the statement
    # joins it rather than because the page filters what it downloaded.
    assert 0 < viewers["total"] < everyone["total"]
    assert {item["role_code"] for item in viewers["items"]} == {"VIEWER"}
    assert sum(entry["count"] for entry in everyone["facets"]["status"]) == everyone["total"]


@pytest.mark.database
def test_search_finds_a_person_by_name_or_email(client, monkeypatch):
    by_name = client.get(
        f"{PREFIX}/admin/users?q=Ada Administrator", headers=_authenticate(monkeypatch)
    ).get_json()
    by_email = client.get(
        f"{PREFIX}/admin/users?q=admin@nucleus.example", headers=_authenticate(monkeypatch)
    ).get_json()

    assert by_name["total"] >= 1
    assert any(item["username"] == "admin" for item in by_name["items"])
    assert by_email["total"] == 1
    assert by_email["items"][0]["username"] == "admin"


@pytest.mark.database
def test_reading_people_requires_users_view(client, monkeypatch):
    _authenticate(monkeypatch, "user", "viewer")
    monkeypatch.setattr("src.core.auth.users.permissions_for", lambda *_args: set())

    response = client.get(
        f"{PREFIX}/admin/users", headers={"Authorization": "Bearer no-permissions"}
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["users.view"]


@pytest.mark.database
def test_the_detail_explains_access_by_role_and_by_group(client, monkeypatch, restore_people):
    """Role alone cannot explain why somebody can cancel a job; groups can."""
    from src.core.data.db import session_scope
    from src.models.identity import Group, User

    target = _user("user")
    with session_scope() as session:
        person = session.scalars(select(User).where(User.id == target.id)).unique().one()
        group = Group(
            name=f"On-call {uuid4().hex[:6]}",
            slug=f"oncall-{uuid4().hex[:8]}",
            kind="TEAM",
            permissions=["jobs.manage"],
        )
        session.add(group)
        session.flush()
        person.groups = [*person.groups, group]

    body = client.get(
        f"{PREFIX}/admin/users/{target.id}", headers=_authenticate(monkeypatch)
    ).get_json()

    access = body["access"]
    assert "jobs.manage" not in access["role_permissions"]
    assert "jobs.manage" in access["effective"]
    # The surprising half, named as such: granted by a group, not by the role.
    assert "jobs.manage" in access["from_groups_only"]
    assert any(group["permissions"] == ["jobs.manage"] for group in body["groups"])

    # Clean up the group the test created.
    with session_scope() as session:
        person = session.scalars(select(User).where(User.id == target.id)).unique().one()
        person.groups = [g for g in person.groups if not g.name.startswith("On-call ")]
        for stale in session.scalars(select(Group).where(Group.name.like("On-call %"))).all():
            session.delete(stale)


@pytest.mark.database
def test_changing_a_role_takes_effect_and_is_audited(client, monkeypatch, restore_people):
    headers = _authenticate(monkeypatch)
    target = _user("user")

    changed = client.put(
        f"{PREFIX}/admin/users/{target.id}", headers=headers, json={"role_code": "ANALYST"}
    )

    assert changed.status_code == 200
    assert changed.get_json()["role_code"] == "ANALYST"

    ledger = client.get(
        f"{PREFIX}/admin/audit?resource_type=user&action=PERMISSION_CHANGE&page_size=5",
        headers=headers,
    ).get_json()
    assert ledger["total"] >= 1
    entry = client.get(
        f"{PREFIX}/admin/audit/{ledger['items'][0]['id']}", headers=headers
    ).get_json()
    assert "role" in {change["field"] for change in entry["changes"]}
