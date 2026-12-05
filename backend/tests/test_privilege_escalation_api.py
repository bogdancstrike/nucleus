"""`users.manage` and `api.manage` must not add up to administrator: privilege escalation api."""

from __future__ import annotations

import uuid

import pytest

from tests.personas import PREFIX, as_each
from tests.privilege_escalation_support import _user_id  # noqa: F401

pytestmark = pytest.mark.database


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
