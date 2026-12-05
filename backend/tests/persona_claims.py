"""The JWT claims a seeded persona signs in with, for tests that fake a token."""

from __future__ import annotations

import uuid


#: The five seeded personas, by the names the realm and the seed give them.
#:
#: Test claims have to carry these. `core/auth/users.sync_user` trusts the identity
#: provider for a person's display name — correctly, since the IdP owns it — so
#: a synthetic claim of `name: "Admin"` silently renames Ada Administrator in
#: the demo database, and the next person to open the app finds a directory of
#: people called "Admin", "Manager" and "User".
PERSONA_NAMES: dict[str, str] = {
    "admin": "Ada Administrator",
    "manager": "Mara Manager",
    "operator": "Otto Operator",
    "analyst": "Ana Analyst",
    "user": "Uma User",
}


#: Suffix for this run's session ids. The test sessions live in the shared
#: database, and a real person signing a persona out of "every other session"
#: (the e2e suite does) revoked fixed ids like `cal-operator` for every later
#: run — a 401 for a test that had nothing to do with sessions.
_RUN = uuid.uuid4().hex[:8]


def persona_claims(username: str, role: str, *, sid: str = "", exact: bool = False) -> dict:
    """The JWT claims a signed-in persona would actually arrive with.

    `exact`: use `sid` as given (a test that looks its own session up by id).
    """
    sid = sid or f"test-{username}"
    if not exact:
        sid = f"{sid}-{_RUN}"
    return {
        "sub": "",
        "email": f"{username}@nucleus.example",
        "preferred_username": username,
        "name": PERSONA_NAMES.get(username, username.title()),
        "sid": sid,
        "realm_access": {"roles": [role]},
    }
