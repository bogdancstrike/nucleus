"""Shared fixtures and helpers for the maps tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


CATALOG = f"{PREFIX}/api/maps/catalog"


PLACES = f"{PREFIX}/api/maps/places"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"maps-{username}"),
    )
    return {"Authorization": f"Bearer maps-{username}"}
