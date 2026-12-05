"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer private search users."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from tests.explorer_support import PREFIX, _authenticate, created_searches  # noqa: F401


@pytest.mark.database
def test_private_search_is_not_discoverable_by_another_user(client, monkeypatch, created_searches):
    owner_headers = _authenticate(monkeypatch)
    created = client.post(
        f"{PREFIX}/api/saved-searches", headers=owner_headers,
        json={
            "name": f"Private explorer {uuid4()}", "resource_type": "task",
            "columns": ["reference", "title"], "sort": "updated_at", "order": "desc",
            "page_size": 25, "view_mode": "table",
        },
    ).get_json()
    created_searches.append(created["id"])

    other_headers = _authenticate(monkeypatch, "user", "viewer")
    listed = client.get(
        f"{PREFIX}/api/saved-searches?resource_type=task", headers=other_headers,
    ).get_json()["items"]
    direct = client.get(f"{PREFIX}/api/saved-searches/{created['id']}", headers=other_headers)

    assert created["id"] not in {item["id"] for item in listed}
    assert direct.status_code == 404


@pytest.mark.database
def test_sharing_needs_the_share_permission(client, monkeypatch, created_searches):
    """A viewer keeps their own searches and publishes none of anyone's."""
    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        colleague = session.scalars(
            select(User).where(User.email == "manager@nucleus.example")
        ).one()

    viewer_headers = _authenticate(monkeypatch, "user", "viewer")
    private = {
        "name": f"Viewer private {uuid4()}", "resource_type": "task",
        "columns": ["reference", "title"], "sort": "updated_at", "order": "desc",
        "page_size": 25, "view_mode": "table",
    }
    own = client.post(f"{PREFIX}/api/saved-searches", headers=viewer_headers, json=private)
    published = client.post(
        f"{PREFIX}/api/saved-searches", headers=viewer_headers,
        json={**private, "name": f"Viewer public {uuid4()}", "scope": "PUBLIC"},
    )
    shared = client.post(
        f"{PREFIX}/api/saved-searches", headers=viewer_headers,
        json={**private, "name": f"Viewer shared {uuid4()}", "member_ids": [str(colleague.id)]},
    )

    created_searches.append(own.get_json()["id"])
    assert own.status_code == 201
    assert published.status_code == 403
    assert shared.status_code == 403
    assert "searches.share" in str(published.get_json()["details"])


@pytest.mark.database
def test_ownership_transfer_is_explicit_and_leaves_the_previous_owner_reading(client, monkeypatch, created_searches):
    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        recipient = session.scalars(
            select(User).where(User.email == "manager@nucleus.example")
        ).one()
        recipient_id, recipient_name = str(recipient.id), recipient.full_name

    owner_headers = _authenticate(monkeypatch)
    created = client.post(
        f"{PREFIX}/api/saved-searches", headers=owner_headers,
        json={
            "name": f"Handover {uuid4()}", "resource_type": "task", "scope": "SHARED",
            "columns": ["reference", "title"], "sort": "updated_at", "order": "desc",
            "page_size": 25, "view_mode": "table",
        },
    ).get_json()
    created_searches.append(created["id"])

    handed = client.post(
        f"{PREFIX}/api/saved-searches/{created['id']}/transfer", headers=owner_headers,
        json={"owner_id": recipient_id},
    )

    assert handed.status_code == 200
    body = handed.get_json()
    assert body["owner"]["id"] == recipient_id
    assert body["owner"]["name"] == recipient_name
    # The previous owner is now a member: still reading, no longer deciding.
    assert created["owner"]["id"] in {member["id"] for member in body["members"]}

    after = client.get(f"{PREFIX}/api/saved-searches/{created['id']}", headers=owner_headers)
    assert after.status_code == 200
    assert after.get_json()["can_edit"] is False
    assert client.put(
        f"{PREFIX}/api/saved-searches/{created['id']}", headers=owner_headers,
        json={"name": "Mine again"},
    ).status_code == 403

    # The handover itself is on the audit trail (§21).
    with session_scope() as session:
        from src.models.platform import AuditLog

        actions = session.scalars(
            select(AuditLog.action).where(AuditLog.resource_id == created["id"])
        ).all()
    assert "TRANSFER" in actions
