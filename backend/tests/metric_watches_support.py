"""Shared fixtures and helpers for the metric watches tests."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


BASE = f"{PREFIX}/api/alerts"


def _auth(monkeypatch, username: str = "admin", role: str = "administrator") -> dict[str, str]:
    monkeypatch.setattr("src.core.auth.tokens.verify_token",
                        lambda _t: persona_claims(username, role, sid=f"alerts-{username}"))
    return {"Authorization": f"Bearer alerts-{username}"}


CONFIG = {"measure": "count", "granularity": "day", "method": "zscore", "sensitivity": "medium",
          "direction": "both", "window": 7, "threshold": None}


@pytest.fixture()
def spike(client):
    """Twenty tickets created now — an unmistakable hourly spike."""
    from src.core.data.db import session_scope
    from src.models.business import Ticket

    ids = []
    with session_scope() as session:
        for index in range(20):
            row = Ticket(reference=f"TKT-Z{uuid4().hex[:8]}", subject=f"Spike probe {index}", priority="CRITICAL")
            session.add(row)
            session.flush()
            ids.append(row.id)
    yield ids
