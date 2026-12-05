"""Repairs for people and what they keep: sessions, roles, the org chart, preferences, favourites, activity.

Each is idempotent: it adds what a database seeded before the feature is missing."""

from __future__ import annotations

from src.core.data.db import session_scope
from src.seed import runner


def sync_sessions(args, engine) -> int:
    """--sync-sessions."""
    # `is_current` is derived from the most recent live sign-in, and the
    # seed used to mark the first five sessions of every user. Idempotent.
    with session_scope() as session:
        result = runner.sync_sessions(session)
    print(
        f"{result['corrected']} session flag(s) corrected across "
        f"{result['people']} people"
    )
    return 0


def sync_roles(args, engine) -> int:
    """--sync-roles."""
    # Not part of a seed run: this is what an *existing* database needs
    # when the permission catalogue grows, and seeding refuses to touch a
    # populated one.
    with session_scope() as session:
        added = runner.sync_roles(session)
    for code, permissions in sorted(added.items()):
        print(f"  {code}: +{', '.join(permissions)}")
    print("roles already match the catalogue" if not added else "roles updated")
    return 0


def sync_org(args, engine) -> int:
    """--sync-org."""
    # An *edit*, unlike the other repairs — safe because the column is
    # derived: `users.department_id` is the truth, and this only stops the
    # cached copy contradicting it.
    with session_scope() as session:
        result = runner.sync_org(session)
    print(
        f"{result['corrected']} departments recounted"
        if result["corrected"]
        else "every department already agrees with its people"
    )
    return 0


def sync_preferences(args, engine) -> int:
    """--sync-preferences."""
    # The declaration in `services/me.py` gains a key and every account
    # seeded before it has a blob without one (§40). Additive, except the
    # seeded collapsed sidebar — a rail of unlabelled icons on first sign-in
    # reads as broken navigation, not as somebody's preference.
    with session_scope() as session:
        result = runner.sync_preferences(session)
    print(
        f"{result['filled']} accounts filled in, {result['expanded']} sidebars expanded"
        if result["filled"]
        else "every account's preferences are already complete"
    )
    return 0


def sync_favorites(args, engine) -> int:
    """--sync-favorites."""
    # Two stores for one fact: the per-row `is_favorite` flags move into
    # `favorites` and the columns are cleared. Idempotent.
    with session_scope() as session:
        result = runner.sync_favorites(session)
    print(
        f"{result['moved']} star(s) moved into favourites, "
        f"{result['already_bookmarked']} already there"
    )
    return 0


def sync_activity(args, engine) -> int:
    """--sync-activity."""
    # The history was drawn from one flat pool of every record, so a
    # dataset was the subject of an event in proportion to its volume —
    # and once scoped to an organization, the administrator's own project
    # filter matched nothing (§34). Additive: an entry records something
    # that happened, and rewriting one would be a lie about the past.
    with session_scope() as session:
        result = runner.sync_activity(session)
    print(
        f"{result['added']} entries added across {result['organizations']} organizations"
        if result["added"]
        else "every organization can already filter the feed by any dataset"
    )
    return 0
