"""Health endpoints, and the codes an orchestrator actually reads: health history."""

from __future__ import annotations

import pytest

from tests.health_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_the_history_says_what_each_service_was_doing(client, monkeypatch):
    """The snapshot answers "is it working now"; this answers "was it" (§24).

    A page that can only report the present cannot answer the question people
    are actually on it for — *was the platform part of what happened at four
    o'clock* — and the incident is then reconstructed from memory. The history
    was already recorded on `service_health.history`; nothing served it.
    """
    from datetime import timedelta

    from sqlalchemy import select

    from src.core.utils.clock import iso, now
    from src.core.data.db import session_scope
    from src.models.platform import ServiceHealth

    # The seeded readings end when the seed ran, so a database seeded more
    # than a week ago has none in the window: give the first service one an
    # hour old (the undo log puts the row back afterwards).
    with session_scope() as session:
        first = session.scalars(
            select(ServiceHealth).order_by(ServiceHealth.category, ServiceHealth.name)
        ).first()
        assert first is not None, "the seed monitors at least one service"
        reading = {"at": iso(now() - timedelta(hours=1)), "status": "HEALTHY", "latency_ms": 12.5}
        first.history = [*(first.history or []), reading]

    headers = _authenticate(monkeypatch, "admin", "administrator")
    body = client.get(
        f"{PREFIX}/health/history?period=7d", headers=headers
    ).get_json()

    assert body["period"] == "7d"
    assert body["periods"] == ["8h", "1d", "7d", "30d"]
    assert body["services"], "the seed monitors at least one service"

    service = body["services"][0]
    assert service["series"], "a window of a week has readings in it"
    # Bucketed rather than truncated: dropping the end of a window answers a
    # different question from the one that was asked.
    assert len(service["series"]) <= 180
    # Two uptime figures, and they are different questions: one is the row's
    # lifetime, one is the window on screen.
    assert "uptime_percent" in service
    assert 0 <= service["window_uptime_percent"] <= 100

    # An outage is a period, not a run of points: consecutive not-healthy
    # readings collapse, so a three-hour outage is one incident and not three.
    for incident in service["incidents"]:
        assert incident["status"] != "HEALTHY"
        assert incident["started_at"] <= incident["ended_at"]


@pytest.mark.database
def test_a_history_needs_a_permission_where_the_probes_do_not(client, monkeypatch):
    """The probes are polled by things that hold no token; this is not one.

    A history is a record of when the platform was broken — operational
    detail rather than a liveness signal — so it is the one health endpoint
    behind `health.view`.
    """
    assert client.get(f"{PREFIX}/health/status").status_code in (200, 503)
    assert client.get(f"{PREFIX}/health/history").status_code == 401

    # But not an administrators-only page: `health.view` is a permission every
    # built-in role carries, because "is the platform all right" is a question
    # anybody using it is entitled to ask. What the token buys is the *record*
    # of when it was not.
    headers = _authenticate(monkeypatch, "user", "viewer")
    assert client.get(f"{PREFIX}/health/history", headers=headers).status_code == 200


@pytest.mark.database
def test_an_unreadable_window_falls_back_rather_than_refusing(client, monkeypatch):
    """A health page that answers a malformed query with a 400 is a health page
    somebody cannot use during the incident it exists for."""
    headers = _authenticate(monkeypatch, "admin", "administrator")
    body = client.get(
        f"{PREFIX}/health/history?period=fortnight&from=not-a-date", headers=headers
    ).get_json()
    assert body["period"] == "1d"
