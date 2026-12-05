"""`users.manage` and `api.manage` must not add up to administrator.

The chain the audit found: a manager put themselves in an administrator-made
group (gaining what it grants), gave another account the ADMINISTRATOR role,
then rotated that person's API client — minting a key that acted as an
administrator. Each link is refused on its own here.
"""

from __future__ import annotations

import dataclasses
import uuid

import pytest
from sqlalchemy import select
from tests.personas import PREFIX, as_each, principal

from src.core.db import session_scope
from src.core.errors import ForbiddenError

pytestmark = pytest.mark.database


def _user_id(username: str):
    from src.models.identity import User

    with session_scope() as session:
        return session.scalars(select(User.id).where(User.username == username)).one()


def _granting_group(client, headers, grants: list[str]) -> dict:
    made = client.post(
        f"{PREFIX}/admin/groups",
        headers=headers("admin"),
        json={"name": f"Escalation probe {uuid.uuid4().hex[:6]}", "kind": "TEAM"},
    )
    assert made.status_code == 201, made.get_json()
    group = made.get_json()
    granted = client.put(
        f"{PREFIX}/admin/groups/{group['id']}/grants",
        headers=headers("admin"),
        json={"permissions": grants},
    )
    assert granted.status_code == 200, granted.get_json()
    return group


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
    from src.services.platform.api_clients import changes, lifecycle
    from src.services.platform.api_clients import client_updates
    from src.services.platform.api_clients import rotation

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


def test_the_api_key_allow_list_understands_ranges():
    from src.core.auth.api_keys import _address_allowed

    assert _address_allowed("10.1.2.3", ["10.0.0.0/8"])
    assert _address_allowed("192.0.2.7", ["192.0.2.7"])
    assert not _address_allowed("192.0.2.8", ["192.0.2.7", "10.0.0.0/8"])
    assert not _address_allowed(None, ["10.0.0.0/8"])
    assert not _address_allowed("not-an-ip", ["10.0.0.0/8"])
    assert _address_allowed("10.0.0.1", ["garbage", "10.0.0.0/8"])


@pytest.mark.parametrize(
    ("peer", "forwarded", "hops", "expected"),
    [
        ("172.18.0.5", "6.6.6.6, 203.0.113.9", 1, "203.0.113.9"),  # spoofed entry ignored
        ("172.18.0.5", "203.0.113.9", 1, "203.0.113.9"),
        ("172.18.0.5", "203.0.113.9", 2, "203.0.113.9"),  # shorter chain than hops
        ("8.8.8.8", "6.6.6.6", 1, "8.8.8.8"),  # not from a proxy: header ignored
        ("172.18.0.5", "", 1, "172.18.0.5"),
        ("172.18.0.5", "6.6.6.6", 0, "172.18.0.5"),
        ("", "", 1, "unknown"),
    ],
)
def test_the_client_address_trusts_only_the_proxy_hops(app, monkeypatch, peer, forwarded, hops, expected):
    from src.config import Config
    from src.core.auth.fingerprint import client_address

    monkeypatch.setattr(Config, "TRUSTED_PROXY_HOPS", hops)
    headers = {"X-Forwarded-For": forwarded} if forwarded else {}
    with app.test_request_context("/", headers=headers, environ_base={"REMOTE_ADDR": peer}):
        assert client_address() == expected


def test_a_viewer_reading_the_directory_does_not_see_where_people_sign_in(client, monkeypatch):
    headers = as_each(monkeypatch)
    admin = _user_id("admin")
    seen = client.get(f"{PREFIX}/admin/users/{admin}", headers=headers("user")).get_json()
    assert seen["sessions"] == [] and seen["sign_ins"] == []
    managed = client.get(f"{PREFIX}/admin/users/{admin}", headers=headers("manager")).get_json()
    assert "sessions" in managed and isinstance(managed["sign_ins"], list)


def test_naming_members_is_sharing_and_needs_the_share_permission(client, monkeypatch):
    """A "PRIVATE" dashboard with member_ids was shared by someone who may not share."""
    headers = as_each(monkeypatch)
    viewer = str(_user_id("user"))
    made = client.post(
        f"{PREFIX}/api/dashboards", headers=headers("operator"),
        json={"name": f"Mine {uuid.uuid4().hex[:6]}", "scope": "PRIVATE", "member_ids": [viewer]},
    )
    assert made.status_code == 403
    assert "searches.share" in made.get_json()["details"]["missing"]
    own = client.post(
        f"{PREFIX}/api/dashboards", headers=headers("operator"),
        json={"name": f"Mine {uuid.uuid4().hex[:6]}", "scope": "PRIVATE"},
    )
    assert own.status_code == 201, own.get_json()
    assert client.put(
        f"{PREFIX}/api/dashboards/{own.get_json()['id']}", headers=headers("operator"),
        json={"member_ids": [viewer]},
    ).status_code == 403
    # Somebody who may share, can.
    assert client.post(
        f"{PREFIX}/api/dashboards", headers=headers("analyst"),
        json={"name": f"Ours {uuid.uuid4().hex[:6]}", "scope": "SHARED", "member_ids": [viewer]},
    ).status_code == 201
