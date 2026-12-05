"""Shared fixtures and helpers for the health tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda token: persona_claims(
            str(token).split("-")[1], str(token).split("-")[2], sid=f"health-{username}"
        ),
    )
    return {"Authorization": f"Bearer health-{username}-{role}"}
