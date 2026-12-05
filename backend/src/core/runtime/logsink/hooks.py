"""Which requests are logged, at which level, and the hooks installed on the app."""

from __future__ import annotations


from flask import g

from src.core.runtime.logsink.writing import record
from src.core.runtime.logsink.describing import _describe


def install(app) -> None:
    """Attach the sink to a Flask app.

    Uses `after_request` to *capture* and `teardown_request` to *write*: at
    `after_request` the response exists but the request's own session may still
    be open, and writing there would interleave two transactions on one
    connection under gevent.
    """
    from time import perf_counter

    @app.before_request
    def _mark_start() -> None:
        g.request_started = perf_counter()

    @app.after_request
    def _capture(response):
        try:
            g.request_log = _describe(response.status_code)
        except Exception:  # noqa: BLE001 - a log line is never worth a 500
            g.request_log = None
        try:
            from src.core.auth.key_usage import capture

            # A keyed request is also usage for its API client (§31).
            g.api_usage = capture(response.status_code)
        except Exception:  # noqa: BLE001 - a usage row is never worth a 500
            g.api_usage = None
        return response

    @app.teardown_request
    def _write(_exception) -> None:
        usage = getattr(g, "api_usage", None)
        if usage:
            from src.core.auth.key_usage import record_usage

            record_usage(usage)
        row = getattr(g, "request_log", None)
        if row is None:
            return
        try:
            record(row)
        except Exception:  # noqa: BLE001 - see the module docstring
            # Guarded here as well as inside `record`, and not because one of
            # them is redundant: an exception raised in `teardown_request`
            # propagates out of `ctx.pop` and fails a request that had already
            # succeeded. Trusting the callee to be safe leaves the whole
            # application one refactor away from an outage, and this is the
            # boundary where "a log line is never worth a 500" has to hold.
            pass
