"""Shared fixtures and helpers for the onboarding tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


BASE = f"{PREFIX}/api/onboarding"


def _auth(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _token: persona_claims(username, role, sid=f"onb-{username}"))
    return {"Authorization": f"Bearer onb-{username}"}
