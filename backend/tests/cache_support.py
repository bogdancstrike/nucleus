"""Shared fixtures and helpers for the cache tests."""

from __future__ import annotations

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"cache-{username}"),
    )
    return {"Authorization": f"Bearer cache-{username}"}


@pytest.fixture(autouse=True)
def clean_generations():
    """Leave the generations where they were found.

    The counters are shared with a running stack, and a test that reset them to
    nothing would make a *deployed* dashboard serve one stale answer. Bumping
    is harmless — it costs one recomputation — so these only ever go up.
    """
    yield
