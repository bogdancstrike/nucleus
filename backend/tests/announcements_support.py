"""Shared fixtures and helpers for the announcements tests."""

from __future__ import annotations

from datetime import timedelta

from src.config import Config
from src.core.utils.clock import iso, now
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


FEED = f"{PREFIX}/api/announcements"


DRAFTS = f"{PREFIX}/api/announcements/drafts"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"notice-{username}"),
    )
    return {"Authorization": f"Bearer notice-{username}"}


def _notice(client, headers, **overrides):
    """Publish one and return it, so each test states its own conditions."""
    moment = now()
    payload = {
        "title": "A notice",
        "body": "Something worth knowing.",
        "category": "NEWS",
        "severity": "INFO",
        "status": "PUBLISHED",
        "publish_at": iso(moment - timedelta(hours=1)),
    }
    payload.update(overrides)
    response = client.post(FEED, json=payload, headers=headers)
    assert response.status_code == 201, response.get_data(as_text=True)
    return response.get_json()
