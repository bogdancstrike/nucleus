"""Shared fixtures and helpers for the activity tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


FEED = f"{PREFIX}/api/activity"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"activity-{username}"),
    )
    return {"Authorization": f"Bearer activity-{username}"}
