"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer saved searches."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from tests.explorer_support import PREFIX, _authenticate, created_searches  # noqa: F401


@pytest.mark.database
def test_the_repair_makes_saved_searches_usable_on_a_list(created_searches):
    """`--sync-searches`, on the two things it fixes (§46).

    A filter key no dataset declares narrows nothing — `apply_filters` iterates
    the *declared* fields — so the row looked correct until the entity lists
    could apply one, at which point it put `f.q=overdue` in the address and
    counted as a filter. And a database whose saved searches all carry
    condition trees has a views menu that can only link to the Data Explorer,
    because a tree is not expressible as facet selects.

    Written through the session rather than the API, because the API would
    reject the unusable key: the rows this repairs were written by the
    generator, which does not go through it.
    """
    from src.core.data.db import session_scope
    from src.models.identity import User
    from src.models.personal import SavedSearch
    from src.seed import catalog, runner

    with session_scope() as session:
        owner = session.scalars(
            select(User).where(User.email == "admin@nucleus.example")
        ).one()
        row = SavedSearch(
            name=f"Explorer repair {uuid4()}", resource_type="task",
            owner_id=owner.id, organization_id=owner.organization_id, scope="PRIVATE",
            filters={"q": "overdue", "priority": "HIGH"},
            sort="due_date", order="asc", columns=["reference", "title"],
            page_size=25, view_mode="table",
        )
        session.add(row)
        session.flush()
        created_searches.append(str(row.id))
        identifier = row.id

    with session_scope() as session:
        first = runner.sync_searches(session)
    with session_scope() as session:
        again = runner.sync_searches(session)
        repaired = session.get(SavedSearch, identifier)
        assert repaired is not None
        # The key that cannot work is gone; the one that can is untouched.
        assert repaired.filters == {"priority": "HIGH"}

        # And every dataset now has a view a list can show.
        for name, resource_type, field, value in catalog.LIST_VIEWS:
            view = session.scalars(
                select(SavedSearch).where(
                    SavedSearch.name == name, SavedSearch.deleted_at.is_(None)
                )
            ).unique().one()
            assert view.resource_type == resource_type
            assert view.filters == {field: value}
            # No tree, which is what makes it applicable to a list at all.
            assert view.condition_tree is None
            assert view.rule_count == 0
            assert view.scope == "PUBLIC"

    assert first["cleaned"] >= 1
    # Additive and idempotent: the second pass finds nothing left to do.
    assert again == {"cleaned": 0, "added": 0}


@pytest.mark.database
def test_shared_search_is_readable_but_only_owner_can_mutate(client, monkeypatch, created_searches):
    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        member = session.scalars(select(User).where(User.email == "user@nucleus.example")).one()

    owner_headers = _authenticate(monkeypatch)
    created = client.post(
        f"{PREFIX}/api/saved-searches", headers=owner_headers,
        json={
            "name": f"Shared explorer {uuid4()}", "resource_type": "task", "scope": "SHARED",
            "member_ids": [str(member.id)], "columns": ["reference", "title"],
            "sort": "updated_at", "order": "desc", "page_size": 25, "view_mode": "list",
        },
    ).get_json()
    created_searches.append(created["id"])

    member_headers = _authenticate(monkeypatch, "user", "viewer")
    opened = client.get(f"{PREFIX}/api/saved-searches/{created['id']}", headers=member_headers)
    denied = client.put(
        f"{PREFIX}/api/saved-searches/{created['id']}", headers=member_headers,
        json={"name": "Taken over"},
    )

    assert opened.status_code == 200
    assert opened.get_json()["can_edit"] is False
    assert denied.status_code == 403
    assert "Only the owner" in denied.get_json()["message"]
