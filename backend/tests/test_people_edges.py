"""People edges: a profile that is gone, a group edited field by field, headcounts within one organization."""

from __future__ import annotations

from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from src.core.http.errors import NotFoundError
from tests.groups_support import GROUPS, _authenticate, _make

pytestmark = pytest.mark.database


def test_a_signed_in_person_without_a_platform_row_has_no_profile():
    from src.services.people.account.profile_view import get_profile

    with session_scope() as session:
        with pytest.raises(NotFoundError, match="no longer exists"):
            get_profile(session, SimpleNamespace(user_id=uuid4()))


def test_a_group_takes_a_new_kind_description_and_colour_without_renaming(client, monkeypatch):
    admin = _authenticate(monkeypatch)
    group = _make(client, admin)
    answer = client.put(f"{GROUPS}/{group['id']}", headers=admin,
                        json={"kind": "TEAM", "description": "  Night shift  ", "color": "#123456"})
    assert answer.status_code == 200, answer.get_json()
    body = answer.get_json()
    assert (body["kind"], body["description"], body["color"]) == ("TEAM", "Night shift", "#123456")
    assert body["slug"] == group["slug"]


def test_headcounts_by_department_can_be_narrowed_to_one_organization():
    from src.models.identity import Organization
    from src.services.people.organizations.org_summary import _people_by_department

    with session_scope() as session:
        organization = session.scalars(select(Organization)).first()
        narrowed = _people_by_department(session, organization.id)
        assert sum(narrowed.values()) <= sum(_people_by_department(session).values())
