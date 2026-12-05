"""Shared fixtures and helpers for the me tests."""

from __future__ import annotations

from src.config import Config


PREFIX = Config.API_PREFIX


def _claims(username: str, role: str) -> dict:
    names = {
        "admin": "Ada Administrator",
        "manager": "Mara Manager",
        "operator": "Otto Operator",
        "analyst": "Ana Analyst",
        "user": "Uma User",
    }
    return {
        # Empty on purpose: these tests exercise email adoption without
        # replacing the real Keycloak subject a local stack may have stored.
        "sub": "",
        "email": f"{username}@nucleus.example",
        "preferred_username": username,
        "name": names.get(username, username.replace(".", " ").title()),
        "sid": f"test-session-{username}",
        "realm_access": {"roles": [role]},
    }


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr("src.core.auth.tokens.verify_token", lambda _token: _claims(username, role))
    return {"Authorization": "Bearer test-token"}
