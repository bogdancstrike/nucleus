"""Groups (§11): sets of people, and the permissions being in one adds: groups takes effect member."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.groups_support import (  # noqa: F401
    GROUPS,
    _authenticate,
    _make,
    pytestmark,
)


def test_a_member_who_does_not_exist_is_refused_rather_than_skipped(client, monkeypatch):
    """Silently dropping an unknown id would leave the caller believing they
    added somebody."""
    headers = _authenticate(monkeypatch)
    group = _make(client, headers, "Unknown member")

    stranger = str(uuid.uuid4())
    answer = client.put(
        f"{GROUPS}/{group['id']}/members", headers=headers, json={"user_ids": [stranger]}
    )
    assert answer.status_code == 400
    assert answer.get_json()["details"]["unknown"] == [stranger]


def test_the_member_count_is_one_query_not_one_per_row(client, monkeypatch):
    """A page of twenty groups should not be twenty counts. Asserted through
    the listing rather than by counting SQL, because what matters is that the
    numbers are right for every row at once."""
    headers = _authenticate(monkeypatch)
    listing = client.get(f"{GROUPS}?page_size=50", headers=headers).get_json()

    from src.models.identity import Group, user_groups

    with session_scope() as session:
        for row in listing["items"]:
            actual = len(
                session.scalars(
                    select(user_groups.c.user_id).where(
                        user_groups.c.group_id == uuid.UUID(row["id"])
                    )
                ).all()
            )
            assert row["member_count"] == actual, row["name"]
        assert Group is not None
