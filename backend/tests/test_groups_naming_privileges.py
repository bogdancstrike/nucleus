"""Groups (§11): sets of people, and the permissions being in one adds: groups naming privileges."""

from __future__ import annotations

from src.core import vocabulary
from src.core.auth import ALL_PERMISSIONS
from tests.groups_support import (  # noqa: F401
    GROUPS,
    _authenticate,
    pytestmark,
)


def test_the_catalogue_answers_both_privileges_separately(client, monkeypatch):
    """So the page decides once which halves of itself to draw, rather than
    guessing per control."""
    admin = client.get(f"{GROUPS}/catalogue", headers=_authenticate(monkeypatch)).get_json()
    assert admin["can_manage_members"] is True
    assert admin["can_manage_grants"] is True

    manager = client.get(
        f"{GROUPS}/catalogue", headers=_authenticate(monkeypatch, "manager", "manager")
    ).get_json()
    assert manager["can_manage_members"] is True
    assert manager["can_manage_grants"] is False

    viewer = client.get(
        f"{GROUPS}/catalogue", headers=_authenticate(monkeypatch, "user", "viewer")
    ).get_json()
    assert viewer["can_manage_members"] is False
    assert viewer["can_manage_grants"] is False


def test_every_seeded_group_grants_only_real_permissions(client, monkeypatch):
    """The seed asserts this at import; this asserts it of the *database*, which
    is what an older seeded installation actually has."""
    headers = _authenticate(monkeypatch)
    listing = client.get(f"{GROUPS}?page_size=100", headers=headers).get_json()
    for row in listing["items"]:
        unknown = set(row["permissions"]) - set(ALL_PERMISSIONS)
        assert not unknown, f"{row['name']} grants {unknown}"


def test_the_kinds_in_the_database_are_all_declared(client, monkeypatch):
    """A kind only in a seeded row is one the page's filter cannot offer."""
    headers = _authenticate(monkeypatch)
    listing = client.get(f"{GROUPS}?page_size=100", headers=headers).get_json()
    kinds = {row["kind"] for row in listing["items"]}
    assert kinds <= set(vocabulary.GROUP_KIND), kinds - set(vocabulary.GROUP_KIND)
