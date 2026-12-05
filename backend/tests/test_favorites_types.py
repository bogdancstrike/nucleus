"""Bookmarks and recents: favorites types."""

from __future__ import annotations

from src.services.records import favorites as service
from tests.favorites_support import (  # noqa: F401
    FAVORITES,
    REPORTS,
    _authenticate,
    _mine,
    pytestmark,
)


def test_the_bookmarkable_types_come_from_the_registry():
    from src.services.records import explorer

    kinds = service.bookmarkable()
    # Derived, so a dataset added to the explorer becomes bookmarkable the
    # same day rather than the day somebody remembers this list.
    assert set(explorer.resources()) <= set(kinds)
    # And the personal objects with their own pages, spelled the way the
    # services that own them spell it.
    assert {"report", "saved_search", "dashboard"} <= set(kinds)


def test_a_type_nothing_addresses_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.post(
        FAVORITES,
        json={
            "resource_type": "nothing-like-this",
            "resource_id": "x",
            "label": "x",
            "url": "/x",
        },
        headers=headers,
    )
    assert answer.status_code == 400
    # A favourite that 404s is worse than no favourite, so the refusal names
    # what can be bookmarked.
    assert "available" in answer.get_json()["details"]


def test_a_bookmark_must_point_inside_the_application(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.post(
        FAVORITES,
        json={
            "resource_type": "ticket",
            "resource_id": "x",
            "label": "Elsewhere",
            "url": "https://example.test/somewhere",
        },
        headers=headers,
    )
    # A "favourite" that navigated off the platform would be a link nobody
    # expects (§76).
    assert answer.status_code == 400


def test_a_bookmark_needs_something_to_point_at(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.post(
        FAVORITES, json={"resource_type": "ticket"}, headers=headers
    )
    assert answer.status_code == 400
    assert set(answer.get_json()["details"]["missing"]) == {"resource_id", "label", "url"}


def test_starring_a_report_puts_it_on_the_favourites_page(client, monkeypatch):
    """The defect this whole change exists for.

    Before it, `Report.is_favorite` was a column and `/favorites` read a
    different table, so a starred report appeared on neither list the reader
    would look at.
    """
    headers = _authenticate(monkeypatch, "manager", "manager")
    made = client.post(
        REPORTS,
        json={
            "name": "Favourite test report",
            "resource_type": "ticket",
            "dimensions": ["status"],
            "metrics": ["count"],
        },
        headers=headers,
    )
    assert made.status_code in (200, 201), made.get_json()
    report = made.get_json()

    try:
        starred = client.put(
            f"{REPORTS}/{report['id']}", json={"is_favorite": True}, headers=headers
        )
        assert starred.status_code == 200
        assert starred.get_json()["is_favorite"] is True

        # The *favourites* endpoint, which is the list a reader opens.
        listed = _mine(client, headers)
        found = [
            item for item in listed["items"] if item["resource_id"] == report["id"]
        ]
        assert found, "a starred report is not on the favourites page"
        assert found[0]["resource_type"] == "report"
        assert found[0]["url"] == f"/reports/{report['id']}"
    finally:
        client.delete(f"{REPORTS}/{report['id']}", headers=headers)
