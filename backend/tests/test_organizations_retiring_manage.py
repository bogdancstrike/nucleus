"""Organizations, departments and teams (§42): the shape of the company: organizations retiring manage."""

from __future__ import annotations

from tests.organizations_support import (  # noqa: F401
    ORGS,
    _any_organization,
    _authenticate,
    pytestmark,
)


def test_changing_it_needs_orgs_manage(client, monkeypatch):
    """A manager holds `users.manage` and not `orgs.manage`: managing people is
    not the same as redrawing the company."""
    admin = _authenticate(monkeypatch)
    organization = _any_organization(client, admin)

    manager = _authenticate(monkeypatch, "manager", "manager")
    assert client.get(f"{ORGS}/{organization['id']}", headers=manager).status_code == 200
    assert (
        client.put(f"{ORGS}/{organization['id']}", headers=manager, json={"city": "Nope"}).status_code
        == 403
    )
    assert (
        client.post(
            f"{ORGS}/{organization['id']}/departments",
            headers=manager,
            json={"name": "Nope", "code": "NOPE"},
        ).status_code
        == 403
    )


def test_the_catalogue_says_whether_the_reader_may_change_anything(client, monkeypatch):
    admin = client.get(f"{ORGS}/catalogue", headers=_authenticate(monkeypatch)).get_json()
    assert admin["can_manage"] is True

    manager = client.get(
        f"{ORGS}/catalogue", headers=_authenticate(monkeypatch, "manager", "manager")
    ).get_json()
    assert manager["can_manage"] is False


def test_a_tenants_revenue_is_not_directory_information(client, monkeypatch):
    """Reading the structure is open at `users.view`, which every role holds —
    so the one commercially sensitive field on the record is withheld unless
    the reader may manage organisations. Withheld rather than zeroed, so a
    reader can tell "not shown to you" from "nothing"."""
    admin = _authenticate(monkeypatch)
    mine = _any_organization(client, admin)
    assert "annual_revenue" in mine

    viewer = _authenticate(monkeypatch, "user", "viewer")
    theirs = client.get(f"{ORGS}?page_size=5", headers=viewer).get_json()["items"][0]
    assert "annual_revenue" not in theirs
    # But the structure itself is readable: that is the point of the split.
    assert theirs["people"] >= 0
    assert theirs["name"]

    tree = client.get(f"{ORGS}/{mine['id']}", headers=viewer).get_json()
    assert "annual_revenue" not in tree["organization"]
    assert tree["departments"] is not None
