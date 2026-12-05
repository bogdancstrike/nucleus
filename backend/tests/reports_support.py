"""Shared fixtures and helpers for the reports tests."""

from __future__ import annotations

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


REPORTS = f"{PREFIX}/api/reports"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda token: persona_claims(
            _persona_of(token), _role_of(token), sid=f"reports-{_persona_of(token)}"
        ),
    )
    return {"Authorization": f"Bearer reports-{username}-{role}"}


def _persona_of(token: str) -> str:
    return str(token).split("-")[1] if "-" in str(token) else "admin"


def _role_of(token: str) -> str:
    parts = str(token).split("-")
    return parts[2] if len(parts) > 2 else "administrator"


@pytest.fixture()
def report(client, monkeypatch):
    """One report owned by the administrator, removed on the way out."""
    headers = _authenticate(monkeypatch)
    response = client.post(
        REPORTS,
        json={
            "name": "Revenue by channel",
            "resource_type": "order",
            "dimensions": [{"field": "channel"}],
            "metrics": [{"aggregation": "sum", "field": "total"}],
            "period": "all_time",
            "visualization": "bar",
        },
        headers=headers,
    )
    assert response.status_code == 201, response.get_json()
    saved = response.get_json()
    try:
        yield saved
    finally:
        _erase(saved["id"])


def _erase(report_id: str) -> None:
    from src.core.data.db import session_scope
    from src.models.personal import Report, ResourceShare

    with session_scope() as session:
        session.query(ResourceShare).filter(
            ResourceShare.resource_type == "report",
            ResourceShare.resource_id == str(report_id),
        ).delete(synchronize_session=False)
        session.query(Report).filter(Report.id == report_id).delete(synchronize_session=False)
