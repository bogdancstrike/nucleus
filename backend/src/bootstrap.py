"""Application assembly — the one place the process is put together.

QF builds the whole API: `FrameworkApp.run()` creates the Flask app, attaches
Flask-RESTX, and mounts every endpoint declared in `maps/endpoint.json`. This
module adds only what QF leaves to the application — the cross-cutting hooks
and the error handlers — and checks the map before any of it runs.

Boot order is load-bearing:

1. the endpoint map is verified, so a bad handler reference refuses to boot
   rather than surfacing as a 500 on first call;
2. QF's `create_app` loads `config.Config` onto `app.config`;
3. correlation and CORS hooks, which read `ALLOWED_ORIGINS` from that config;
4. the request-log sink, which writes the id those hooks assign — so a
   correlation id on an error screen is one `/admin/logs` can find (§22);
5. error handlers last, on both the app and the Api — Flask-RESTX handles
   exceptions inside `Resource.dispatch_request`, so an `@app.errorhandler`
   alone never sees anything raised by a mounted endpoint.

The namespace in the map is the URL prefix: QF mounts a namespace at `/{name}`,
so the `platform` namespace is what puts every route under `/platform`.
"""

from __future__ import annotations

from pathlib import Path

from flask import Flask

from src.config import Config

#: `backend/` — the app root QF resolves `maps/endpoint.json` and `instance/`
#: against.
BACKEND_ROOT = Path(__file__).resolve().parents[1]


def create_application() -> Flask:
    """Build the fully wired Flask application."""
    from framework.app import FrameworkApp
    from framework.commons.logger import logger as log
    from framework.config.settings import FrameworkSettings

    from src.api import endpoint_map
    from src.core.correlation import install_flask_hooks
    from src.core.logsink import install as install_request_log
    from src.core.errors import install_flask_error_handlers, install_restx_error_handlers

    # Before anything is mounted: every handler the map names must import, and
    # the namespace must agree with the prefix the frontend and proxy expect.
    endpoint_map.verify()
    endpoint_map.check_prefix(Config.API_PREFIX)
    refuse_unsafe_configuration()

    settings = FrameworkSettings(
        # No Kafka in this template. QF's runner still imports the ETL module at
        # load time — hence the kafka/redis entries in requirements.txt — but
        # nothing connects.
        enable_etl=False,
        enable_api=True,
        enable_dynamic_endpoints=True,
        endpoint_json_path=endpoint_map.ENDPOINT_MAP_RELATIVE,
        api_host="0.0.0.0",
        api_port=Config.API_PORT,
        api_version=Config.APP_VERSION,
        api_title=Config.APP_NAME,
        api_description=Config.APP_DESCRIPTION,
        enable_tracing=Config.ENABLE_TRACING,
        otlp_endpoint=Config.OTLP_ENDPOINT or None,
        service_name=Config.SERVICE_NAME,
    )

    handles = FrameworkApp(settings, app_root=BACKEND_ROOT).run()
    app = handles.app

    # A 60 MB JSON body used to be read and parsed before any validator saw
    # it; past this size the request is refused unread (413).
    app.config["MAX_CONTENT_LENGTH"] = Config.MAX_REQUEST_MB * 1024 * 1024
    # Flask-RESTX appended "did you mean /platform/…?" to a 404 — a route map
    # for whoever probes, including routes behind switched-off features.
    app.config["RESTX_ERROR_404_HELP"] = False
    _refuse_non_finite_json(app)
    install_flask_hooks(app)
    # After the correlation hooks, because a log line's whole value is the id
    # they assign — and before the error handlers, so a request that fails
    # inside one still reaches `teardown_request` with a level of ERROR.
    install_request_log(app)
    # After the request log, so a refused call is still a logged one; the
    # gate raises `feature_disabled`, which the error handlers below render.
    from src.core.features import install as install_feature_gate

    install_feature_gate(app)
    _install_websocket(app)
    install_restx_error_handlers(handles.api)
    install_flask_error_handlers(app)

    log.info(
        f"{Config.APP_NAME} {Config.APP_VERSION} ready: "
        f"{len(endpoint_map.routes())} endpoints under {Config.API_PREFIX} "
        f"[{Config.ENVIRONMENT}]",
        "green",
    )
    return app


def _refuse_non_finite_json(app: Flask) -> None:
    """Request bodies may not carry `NaN`, `Infinity` or a number like `1e400`.

    Python's `json` accepts all three (the last as `inf`), and they then reach
    validators written for numbers — `int(inf)` is an `OverflowError` nobody
    catches, a 500 for a typo. Refused at parse time, so every body reader
    (`json_body`, `get_json(silent=True)`) sees an invalid body instead.
    """
    import math

    base = type(app.json)

    def _reject(token: str):
        raise ValueError(f"{token} is not a JSON number")

    def _finite(token: str) -> float:
        value = float(token)
        if not math.isfinite(value):
            raise ValueError(f"{token} is out of range")
        return value

    class FiniteJSONProvider(base):  # type: ignore[misc, valid-type]
        def loads(self, s, **kwargs):
            kwargs.setdefault("parse_constant", _reject)
            kwargs.setdefault("parse_float", _finite)
            return super().loads(s, **kwargs)

    app.json = FiniteJSONProvider(app)


#: Environments in which the development defaults are acceptable.
DEVELOPMENT_ENVIRONMENTS = frozenset({"local", "dev", "development", "test", "load", "ci"})

#: The `SECRET_KEY` the code ships with.
DEFAULT_SECRET_KEY = "dev-only-change-me"


def refuse_unsafe_configuration() -> None:
    """Refuse to start a deployment that still uses the published secret.

    `SECRET_KEY` signs dashboard unlock grants, form challenges and local
    storage URLs; with the default from this repository anybody can forge
    them. Fine on a laptop, a startup error anywhere else.
    """
    environment = str(Config.ENVIRONMENT or "").strip().lower()
    if environment in DEVELOPMENT_ENVIRONMENTS:
        return
    if not Config.SECRET_KEY or Config.SECRET_KEY == DEFAULT_SECRET_KEY or len(Config.SECRET_KEY) < 16:
        raise RuntimeError(
            f"SECRET_KEY is unset, too short or the published default; set a random one "
            f"for ENVIRONMENT={Config.ENVIRONMENT!r}."
        )


def _install_websocket(app: Flask) -> None:
    """Mount the live channel, and start the cross-worker relay.

    Both are best-effort. A platform whose notification centre falls back to
    polling is a working platform; one that refuses to boot because a WebSocket
    library is missing is not.
    """
    from framework.commons.logger import logger as log

    try:
        from flask_sock import Sock

        from src.api.collaboration.websocket import register
        from src.services.collaboration import live

        # Two options, and the second one is load-bearing:
        #
        # * `ping_interval` — protocol-level pings are the server's business;
        #   the application-level heartbeat in websocket.py is what survives a
        #   proxy that strips them.
        # * `subprotocols` — the browser sends the access token *as* a
        #   subprotocol, because a `WebSocket` constructor cannot set an
        #   `Authorization` header. RFC 6455 then requires the client to fail
        #   the connection if the server accepts the handshake without
        #   selecting one of the offered protocols. Without this the socket
        #   opens, authenticates, and is closed by the browser a millisecond
        #   later with no status code — which looks exactly like a proxy
        #   problem and is not one.
        app.config.setdefault(
            "SOCK_SERVER_OPTIONS", {"ping_interval": 25, "subprotocols": ["bearer"]}
        )
        sock = Sock(app)
        register(app, sock)
        live.start_relay()
    except ImportError as exc:
        log.warning(f"live: websockets unavailable ({exc}); clients will poll", "yellow")
