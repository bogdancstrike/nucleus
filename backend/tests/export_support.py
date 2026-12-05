"""Shared fixtures and helpers for the export tests."""

from __future__ import annotations

import contextlib

from src.config import Config
from src.core.files import export
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


COLUMNS = [export.Column("reference", "Reference"), export.Column("title")]


def _claims(username: str, role: str) -> dict:
    return persona_claims(username, role, sid=f"export-{username}")


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token", lambda _token: _claims(username, role))
    return {"Authorization": f"Bearer export-{username}"}


@contextlib.contextmanager
def _null_scope():
    """A session that is never used: `count_of` is stubbed above it."""
    yield None
