"""Tags: tags access."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.services.records import tags as service
from tests.tags_support import TAGS, _authenticate, scratch_tag  # noqa: F401


def test_two_spellings_are_one_tag():
    """The rule that makes a vocabulary a vocabulary.

    Without it a filter for one spelling finds a third of the rows and reports
    it as all of them, which is the failure mode of free-text classification.
    """
    assert service.slugify("Urgent") == "urgent"
    assert service.slugify("  URGENT  ") == "urgent"
    assert service.slugify("Needs Review!") == "needs-review"
    assert service.slugify("") == ""


def test_the_vocabulary_needs_a_bearer_token(client):
    assert client.get(TAGS).status_code == 401
    assert client.post(TAGS, json={"name": "x"}).status_code == 401


@pytest.mark.database
def test_reading_the_vocabulary_needs_nothing_more_than_signing_in(client, monkeypatch):
    # A picker that cannot list the options is not a picker, and the page is
    # worth opening to find out what the tags *mean*.
    _authenticate(monkeypatch, "user", "viewer")
    response = client.get(TAGS, headers={"Authorization": "Bearer tags-user"})

    assert response.status_code == 200
    body = response.get_json()
    assert body["total"] > 0
    # And it says which permission curating them needs, rather than hiding.
    assert body["can_manage"] is False


@pytest.mark.database
def test_curating_the_vocabulary_needs_its_own_permission(client, monkeypatch):
    """A rename changes what every record carrying the tag says.

    An operator may edit records all day — including *applying* tags — and
    still not own the vocabulary, which is a different act.
    """
    _authenticate(monkeypatch, "operator", "operator")
    headers = {"Authorization": "Bearer tags-operator"}

    refused = client.post(TAGS, json={"name": "operator-tag"}, headers=headers)
    assert refused.status_code == 403
    assert refused.get_json()["details"]["missing"] == ["tags.manage"]


@pytest.mark.database
def test_a_name_that_already_exists_is_refused_by_name(client, monkeypatch, scratch_tag):
    headers = _authenticate(monkeypatch)
    # Including a different spelling of it, because they are one tag.
    for name in (scratch_tag["name"], scratch_tag["name"].upper()):
        response = client.post(TAGS, json={"name": name}, headers=headers)
        assert response.status_code == 409, name
        # Named, so the answer is "it is already there" rather than "no".
        assert response.get_json()["details"]["slug"] == scratch_tag["slug"]


@pytest.mark.database
def test_a_colour_that_is_not_a_colour_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.post(TAGS, json={"name": "bad-colour", "color": "red"}, headers=headers)
    assert response.status_code == 400
    assert response.get_json()["details"]["field"] == "color"


@pytest.mark.database
def test_a_system_tag_can_be_recoloured_but_not_renamed_or_removed(client, monkeypatch):
    """Its name is quoted by automations, saved searches and reports.

    Renaming it would silently change what those match; deleting it would
    silently match nothing. Recolouring changes nothing but the picture.
    """
    from src.core.data.db import session_scope
    from src.models.content import Tag

    headers = _authenticate(monkeypatch)
    with session_scope() as session:
        system = session.scalars(select(Tag).where(Tag.is_system.is_(True))).first()
        assert system is not None, "the seed should carry at least one system tag"
        tag_id, original_name, original_colour = str(system.id), system.name, system.color

    renamed = client.put(f"{TAGS}/{tag_id}", json={"name": "renamed"}, headers=headers)
    assert renamed.status_code == 400
    assert renamed.get_json()["details"]["is_system"] is True

    removed = client.delete(f"{TAGS}/{tag_id}", headers=headers)
    assert removed.status_code == 400
    assert removed.get_json()["details"]["is_system"] is True

    try:
        recoloured = client.put(f"{TAGS}/{tag_id}", json={"color": "#123456"}, headers=headers)
        assert recoloured.status_code == 200
        assert recoloured.get_json()["color"] == "#123456"
        # And the name is untouched, which is the whole point.
        assert recoloured.get_json()["name"] == original_name
    finally:
        client.put(f"{TAGS}/{tag_id}", json={"color": original_colour}, headers=headers)
