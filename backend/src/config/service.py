"""This process's identity, HTTP surface and what the QF framework expects to find."""

from __future__ import annotations

import os

from src.config.env import _flag, _int


class ServiceSettings:
    # ── Identity of this process ─────────────────────────────────────────
    SERVICE_NAME = os.getenv("SERVICE_NAME", "platform-api")
    ENVIRONMENT = os.getenv("ENVIRONMENT", "local")
    APP_NAME = os.getenv("APP_NAME", "Nucleus")
    APP_DESCRIPTION = os.getenv("APP_DESCRIPTION", "Enterprise Application Template Platform")
    #: Shown on the health page and in the Swagger document. Set from the build
    #: (a tag or a short SHA) so a running process can be identified.
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
    BUILD_REF = os.getenv("BUILD_REF", "dev")

    # ── HTTP ─────────────────────────────────────────────────────────────
    API_PORT = _int("API_PORT", 5101)
    API_PREFIX = os.getenv("API_PREFIX", "/platform")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    #: How many reverse proxies in front of the API append to
    #: `X-Forwarded-For` (the bundled nginx is one). The caller's address is
    #: the entry that many hops from the right; anything further left was
    #: written by the caller and is never trusted (`core.auth.sessions`).
    TRUSTED_PROXY_HOPS = _int("TRUSTED_PROXY_HOPS", 1)
    #: Let webhooks and other user-configured outbound calls reach private,
    #: loopback and link-local addresses (`core.http.outbound`). Off: a rule's URL
    #: must not be a way into the deployment's own network.
    OUTBOUND_ALLOW_PRIVATE = _flag("OUTBOUND_ALLOW_PRIVATE", False)
    ALLOWED_ORIGINS = [
        o.strip()
        for o in os.getenv(
            "ALLOWED_ORIGINS", "http://localhost:5174,http://localhost:3000"
        ).split(",")
        if o.strip()
    ]

    # ── QF framework expects these to exist even with the ETL disabled ───
    KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "")
    WORKER_NAME = SERVICE_NAME
    ERROR_TOPIC = os.getenv("ERROR_TOPIC", "platform.dlq")
