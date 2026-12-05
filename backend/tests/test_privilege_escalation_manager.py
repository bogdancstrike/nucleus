"""`users.manage` and `api.manage` must not add up to administrator: privilege escalation manager."""

from __future__ import annotations

import dataclasses
import uuid

import pytest

from tests.personas import PREFIX, as_each, principal
from src.core.data.db import session_scope
from src.core.http.errors import ForbiddenError
from tests.privilege_escalation_support import _granting_group, _user_id  # noqa: F401

pytestmark = pytest.mark.database


def test_a_manager_cannot_join_a_group_granting_more_than_they_hold(client, monkeypatch):
    headers = as_each(monkeypatch)
    group = _granting_group(client, headers, ["api.manage", "roles.manage"])
    manager = str(_user_id("manager"))

    joined = client.put(
        f"{PREFIX}/admin/groups/{group['id']}/members",
        headers=headers("manager"),
        json={"user_ids": [manager]},
    )
    assert joined.status_code == 403
    assert set(joined.get_json()["details"]["beyond"]) == {"api.manage", "roles.manage"}

    # The other door to the same room: the user editor's group list.
    via_user = client.put(
        f"{PREFIX}/admin/users/{manager}",
        headers=headers("manager"),
        json={"group_ids": [group["id"]]},
    )
    assert via_user.status_code == 403

    # Whoever holds the matrix may hand it out.
    assert client.put(
        f"{PREFIX}/admin/groups/{group['id']}/members",
        headers=headers("admin"),
        json={"user_ids": [str(_user_id("operator"))]},
    ).status_code == 200
    # ...and a manager may not take it back off somebody either.
    assert client.put(
        f"{PREFIX}/admin/groups/{group['id']}/members",
        headers=headers("manager"),
        json={"user_ids": []},
    ).status_code == 403


def test_a_group_granting_nothing_beyond_the_caller_is_theirs_to_fill(client, monkeypatch):
    headers = as_each(monkeypatch)
    group = _granting_group(client, headers, ["records.view"])
    answer = client.put(
        f"{PREFIX}/admin/groups/{group['id']}/members",
        headers=headers("manager"),
        json={"user_ids": [str(_user_id("operator"))]},
    )
    assert answer.status_code == 200, answer.get_json()


def test_a_manager_cannot_promote_anybody_above_themselves(client, monkeypatch):
    headers = as_each(monkeypatch)
    operator = _user_id("operator")
    promoted = client.put(
        f"{PREFIX}/admin/users/{operator}",
        headers=headers("manager"),
        json={"role_code": "ADMINISTRATOR"},
    )
    assert promoted.status_code == 403
    # A role at or below their own is still theirs to give.
    assert client.put(
        f"{PREFIX}/admin/users/{operator}",
        headers=headers("manager"),
        json={"role_code": "ANALYST"},
    ).status_code == 200


def test_a_manager_cannot_suspend_or_demote_an_administrator(client, monkeypatch):
    headers = as_each(monkeypatch)
    admin = _user_id("admin")
    for change in ({"status": "SUSPENDED"}, {"role_code": "VIEWER"}):
        answer = client.put(f"{PREFIX}/admin/users/{admin}", headers=headers("manager"), json=change)
        assert answer.status_code == 403, change


def test_an_api_client_is_changed_only_by_its_owner_or_an_administrator(app, client, monkeypatch):
    from src.services.platform.api_clients import client_updates, lifecycle, rotation

    headers = as_each(monkeypatch)
    made = client.post(
        f"{PREFIX}/admin/api-clients", headers=headers("admin"), json={"name": f"Owned {uuid.uuid4().hex[:6]}"}
    )
    assert made.status_code == 201, made.get_json()
    client_id = made.get_json()["id"]

    # A manager who was granted `api.manage` — the state the chain reached.
    manager = principal(app, "manager")
    manager = dataclasses.replace(manager, permissions=manager.permissions | {"api.manage"})
    with session_scope() as session:
        with pytest.raises(ForbiddenError):
            rotation.rotate(session, client_id, {}, principal=manager)
        with pytest.raises(ForbiddenError):
            client_updates.update(session, client_id, {"name": "Taken over"}, principal=manager)
        with pytest.raises(ForbiddenError):
            lifecycle.remove(session, client_id, principal=manager)

    detail = client.get(f"{PREFIX}/admin/api-clients/{client_id}", headers=headers("admin")).get_json()
    credential = (detail.get("credentials") or [{}])[0].get("id")
    if credential:
        with session_scope() as session, pytest.raises(ForbiddenError):
            lifecycle.revoke(session, credential, principal=manager)

    # The owner still can.
    assert client.post(
        f"{PREFIX}/admin/api-clients/{client_id}/rotate", headers=headers("admin"), json={}
    ).status_code in (200, 201)


def test_the_impersonation_header_obeys_the_rank_rule(app):
    from src.core.auth.impersonation import impersonate

    manager = principal(app, "manager")
    manager = dataclasses.replace(manager, permissions=manager.permissions | {"users.impersonate"})
    with pytest.raises(ForbiddenError):
        impersonate(manager, str(_user_id("admin")))
    # Down the ranks it still works.
    assert impersonate(manager, str(_user_id("user"))).username == "user"
