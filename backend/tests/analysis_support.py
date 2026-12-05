"""Shared fixtures and helpers for the analysis tests."""

from __future__ import annotations

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


RUN = f"{PREFIX}/api/analysis/run"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"analysis-{username}"),
    )
    return {"Authorization": f"Bearer analysis-{username}"}
