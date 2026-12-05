"""Shared fixtures and helpers for the quality tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


QUALITY = f"{PREFIX}/admin/quality"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"quality-{username}"),
    )
    return {"Authorization": f"Bearer quality-{username}"}
