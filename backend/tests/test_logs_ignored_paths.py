"""The system log: the sink that writes it and the viewer that reads it (§22): logs ignored paths."""

from __future__ import annotations

import pytest
from sqlalchemy import func, select

from src.core.runtime import logsink
from src.core.data.db import session_scope
from tests.logs_support import (  # noqa: F401
    PREFIX,
    _authenticate,
    pytestmark,
)


@pytest.mark.parametrize(
    "path",
    [
        f"{PREFIX}/health/live",
        f"{PREFIX}/health/ready",
        f"{PREFIX}/admin/logs",
        f"{PREFIX}/admin/logs/tail",
        # The websocket, which is not a request at all — see below.
        f"{PREFIX}/live",
        "/metrics",
        "/swagger.json",
    ],
)
def test_the_noisy_paths_are_not_logged(path):
    """Health answers every few seconds and would bury everything else; the log
    endpoints would each write a line about being read, which is a table that
    grows while somebody looks at it and a tail that never goes quiet."""
    assert any(path.startswith(prefix) for prefix in logsink.IGNORED_PREFIXES)


def test_the_live_socket_is_not_logged_as_a_request():
    """A socket's "duration" is how long somebody left the page open.

    The first version of this sink logged three of them at sixteen seconds
    each, and a demo left open overnight would have written a WARNING claiming
    a request took eight hours — which both floods the slow-request heuristic
    and empties the level column of meaning. Only the real traffic the sink
    produced showed it.
    """
    assert f"{PREFIX}/live" in logsink.IGNORED_PREFIXES


def test_the_ignore_list_follows_the_configured_prefix():
    """Written as "/platform" it would silently stop excluding anything the
    moment a deployment moved the prefix — and the first thing it would start
    logging is its own log reads."""
    assert all(
        prefix.startswith(PREFIX) or prefix.startswith("/")
        for prefix in logsink.IGNORED_PREFIXES
    )
    assert any(prefix.startswith(f"{PREFIX}/") for prefix in logsink.IGNORED_PREFIXES)


def test_the_health_probe_really_leaves_nothing_behind(client):
    """The list above is a claim about strings; this is the claim about rows."""
    from src.models.platform import SystemLog

    with session_scope() as session:
        before = session.scalar(select(func.count()).select_from(SystemLog))

    for _ in range(3):
        client.get(f"{PREFIX}/health/live")

    with session_scope() as session:
        after = session.scalar(select(func.count()).select_from(SystemLog))
    assert after == before


def test_a_malformed_traceparent_does_not_stop_the_line(client, monkeypatch):
    """Some caller's SDK will send a broken header, and the line still matters."""
    headers = _authenticate(monkeypatch)
    headers["traceparent"] = "this-is-not-a-traceparent"
    answer = client.get(f"{PREFIX}/api/me", headers=headers)
    assert answer.status_code == 200

    from src.models.platform import SystemLog

    with session_scope() as session:
        row = session.scalar(
            select(SystemLog).where(
                SystemLog.correlation_id == answer.headers["X-Correlation-ID"]
            )
        )
    assert row is not None
    assert row.trace_id is None


def test_a_real_traceparent_is_kept_so_a_trace_joins_up():
    trace = "4bf92f3577b34da6a3ce929d0e0e4736"
    assert logsink._trace_id(f"00-{trace}-00f067aa0ba902b7-01") == trace
    assert logsink._trace_id("00-tooshort-00f067aa0ba902b7-01") is None
    assert logsink._trace_id(None) is None
    assert logsink._trace_id("") is None
