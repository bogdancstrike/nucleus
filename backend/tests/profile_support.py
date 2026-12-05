"""Shared fixtures and helpers for the profile tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


MINE = f"{PREFIX}/api/profile"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"profile-{username}"),
    )
    return {"Authorization": f"Bearer profile-{username}"}


def _someone_else(client, headers, *, mine_id: str) -> str:
    """Another person's id, from the directory the caller can already read."""
    people = client.get(f"{PREFIX}/api/directory/people", headers=headers).get_json()
    other = next(row for row in people["items"] if row["id"] != mine_id)
    return str(other["id"])
