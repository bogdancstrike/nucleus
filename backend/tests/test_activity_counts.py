"""The activity feed (§35, §48): activity counts."""

from __future__ import annotations

import pytest

from tests.activity_support import FEED, _authenticate  # noqa: F401


def test_the_feed_needs_a_bearer_token(client):
    assert client.get(FEED).status_code == 401


def test_initials_are_one_rule_rather_than_two_that_disagree():
    """The same person must not get two avatars.

    This was written twice: the directory took the first and *last* words, the
    user endpoint took the first *two*. "Ada Marie Administrator" was `AA` on
    one screen and `AM` on another, and nothing said which was wrong.
    """
    from src.core.utils.naming import initials

    assert initials("Ada Administrator") == "AA"
    # The case that separated the two copies.
    assert initials("Ada Marie Administrator") == "AA"
    assert initials("Prince") == "P"
    assert initials("") == "?"
    assert initials(None) == "?"


def test_the_kind_vocabulary_matches_what_writes_it():
    """The strip's kinds and `_activity_kind`'s outputs must be the same set.

    They are written in two places because one is a *vocabulary with labels
    and an order* and the other is a function over an action. Two lists that
    have to agree and nothing checking they do is how a page ends up unable to
    show a kind the platform is recording — silently, because an unlisted kind
    simply never appears.
    """
    from src.core.audit import _activity_kind
    from src.services.collaboration.activity_entries import KIND_LABELS

    actions = (
        "CREATE", "UPDATE", "DELETE", "COMMENT", "UPLOAD", "DOWNLOAD",
        "PERMISSION_CHANGE", "CONFIGURATION_CHANGE", "STATUS_CHANGE",
        "LOGIN", "LOGOUT", "LOGIN_FAILED", "IMPERSONATE", "SESSION_REVOKE",
        "ASSIGN", "EXPORT", "IMPORT", "BULK_UPDATE", "VIEW", "JOB_FAILED",
    )
    produced = {_activity_kind(action) for action in actions}
    assert produced <= set(KIND_LABELS), produced - set(KIND_LABELS)


@pytest.mark.database
def test_the_strip_counts_the_whole_match_not_the_page(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = client.get(f"{FEED}?period=all_time&page_size=5", headers=headers).get_json()

    assert len(body["items"]) <= 5
    counted = sum(entry["count"] for entry in body["kinds"])
    # The strip is the whole dataset's story, not the five rows on screen —
    # counting the page would give a number that silently means "of the five
    # I have" (§71).
    assert counted == body["matched"]
    assert counted > len(body["items"])
    assert body["total"] == counted


@pytest.mark.database
def test_choosing_a_kind_leaves_the_other_counts_alone(client, monkeypatch):
    """A strip whose numbers move when you use it cannot be used to compare."""
    headers = _authenticate(monkeypatch)
    everything = client.get(f"{FEED}?period=all_time", headers=headers).get_json()
    chosen = next(entry for entry in everything["kinds"] if entry["count"] > 0)

    narrowed = client.get(
        f"{FEED}?period=all_time&kind={chosen['key']}", headers=headers
    ).get_json()

    assert {entry["key"]: entry["count"] for entry in narrowed["kinds"]} == {
        entry["key"]: entry["count"] for entry in everything["kinds"]
    }
    # …while the rows themselves are only that kind, and the total follows.
    assert {item["kind"] for item in narrowed["items"]} == {chosen["key"]}
    assert narrowed["total"] == chosen["count"]


@pytest.mark.database
def test_every_kind_is_offered_even_at_zero(client, monkeypatch):
    """A kind that vanishes when nothing has happened teaches a reader that the
    platform has stopped recording it."""
    from src.services.collaboration.activity_entries import KINDS

    headers = _authenticate(monkeypatch)
    body = client.get(f"{FEED}?period=all_time", headers=headers).get_json()

    assert [entry["key"] for entry in body["kinds"]] == [key for key, _ in KINDS]
    assert all("label" in entry for entry in body["kinds"])


@pytest.mark.database
def test_an_entry_carries_where_its_subject_lives(client, monkeypatch):
    """The path comes from the resource declaration, not from a URL the browser
    assembles — a feed that built its own links would be a second router."""
    headers = _authenticate(monkeypatch)
    body = client.get(
        f"{FEED}?period=all_time&resource_type=project", headers=headers
    ).get_json()

    assert body["items"], "the seed records nothing against projects"
    for item in body["items"]:
        assert item["resource_type"] == "project"
        assert item["resource_path"] == f"/projects/{item['resource_id']}"
        assert item["summary"]
        assert item["kind_label"]
        # Initials from the server's one rule, not a split in the browser.
        if item["actor"]["name"]:
            assert item["actor"]["initials"]
