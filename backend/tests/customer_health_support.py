"""Shared fixtures and helpers for the customer health tests."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from src.config import Config
from src.services.records import customer_health as service
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


BASE = f"{PREFIX}/api/customer-health"


TODAY = datetime(2026, 11, 12, 12, 0, tzinfo=timezone.utc)


def _auth(monkeypatch, username: str = "admin", role: str = "administrator") -> dict[str, str]:
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _t: persona_claims(username, role, sid=f"health-{username}"))
    return {"Authorization": f"Bearer health-{username}"}


@pytest.fixture()
def restore_model():
    """The model is live configuration — put it back however the test ends."""
    from src.core.data.db import session_scope

    with session_scope() as session:
        row = service.active_model(session)
        saved = (dict(row.weights), {k: dict(v) for k, v in (row.thresholds or {}).items()}, row.name)
    yield
    with session_scope() as session:
        row = service.active_model(session)
        row.weights, row.thresholds, row.name = saved
    with session_scope() as session:
        service.recompute(session, notify=False)
