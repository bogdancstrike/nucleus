"""The developer portal (§31) and calling the API with a client's key: developer portal keys and seed."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.core.utils.clock import now
from src.core.data.db import session_scope
from tests.developer_portal_support import PREFIX, _auth, _client  # noqa: F401


@pytest.mark.database
def test_a_key_that_cannot_be_used_says_why(client, monkeypatch):
    from src.models.platform import ApiClient, ApiCredential

    admin = _auth(monkeypatch)
    assert client.get(f"{PREFIX}/api/me", headers={"X-Api-Key": "nope"}).status_code == 401
    assert client.get(f"{PREFIX}/api/me", headers={"X-Api-Key": "nuc_" + "x" * 40}).status_code == 401

    made = _client(client, admin)
    key = {"X-Api-Key": made["secret"]}
    credential_id = made["credential"]["id"]

    def edit(**changes):
        with session_scope() as session:
            credential = session.get(ApiCredential, credential_id)
            api_client = session.get(ApiClient, made["id"])
            for name, value in changes.items():
                setattr(credential if name in ("expires_at", "revoked_at") else api_client, name, value)

    edit(expires_at=now() - timedelta(minutes=1))
    assert "expired" in client.get(f"{PREFIX}/api/me", headers=key).get_json()["message"]
    edit(expires_at=None, revoked_at=now())
    assert "revoked" in client.get(f"{PREFIX}/api/me", headers=key).get_json()["message"]
    edit(revoked_at=None, status="SUSPENDED")
    assert "not active" in client.get(f"{PREFIX}/api/me", headers=key).get_json()["message"]
    edit(status="ACTIVE", allowed_ips=["10.9.9.9"])
    assert client.get(f"{PREFIX}/api/me", headers=key).status_code == 403
    edit(allowed_ips=None, rate_limit_per_minute=1)
    assert client.get(f"{PREFIX}/api/me", headers=key).status_code == 200
    assert client.get(f"{PREFIX}/api/me", headers=key).status_code == 429


@pytest.mark.database
def test_the_seed_adds_real_examples_and_tops_up_thin_usage(monkeypatch):
    from src.seed import developers as seed

    with session_scope() as session:
        first = seed.populate(session)
        assert set(first) == {"examples", "usage_rows"}
        assert seed.populate(session)["examples"] == 0
        # A thin window is topped up; a full one is left alone.
        monkeypatch.setattr(seed, "THIN", 10**9)
        assert seed._usage(session) > 0
        monkeypatch.setattr(seed, "THIN", 0)
        assert seed._usage(session) == 0
        session.rollback()
