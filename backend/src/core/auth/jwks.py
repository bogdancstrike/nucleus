"""The signing keys: fetched from Keycloak, cached, and their health."""

from __future__ import annotations

import threading
import time
from typing import Any

import requests

from src.config import Config


class _JwksCache:
    """Realm signing keys, refreshed on a miss or when stale.

    A cache miss on an unknown `kid` triggers exactly one refresh — that is
    what makes a Keycloak key rotation self-healing instead of a restart.
    """

    #: After a failed fetch, how long before another is attempted. Without it
    #: an unreachable Keycloak made *every* request with a stale cache try a
    #: fetch — each one a 5 s wait behind the lock when Keycloak hangs rather
    #: than refuses (docs/testing/chaos.md).
    RETRY_SECONDS = 15.0

    def __init__(self) -> None:
        self._keys: dict[str, dict] = {}
        self._fetched_at = 0.0
        self._failed_at = 0.0
        self._lock = threading.Lock()

    def _stale(self) -> bool:
        return (time.time() - self._fetched_at) > Config.JWKS_CACHE_TTL

    def _backing_off(self) -> bool:
        return (time.time() - self._failed_at) < self.RETRY_SECONDS

    def get(self, kid: str) -> dict | None:
        if kid in self._keys and not self._stale():
            return self._keys[kid]
        if not self._backing_off():
            self.refresh()
        # A stale key is still the realm's key: Keycloak being unreachable
        # must not sign everybody out, so the last keys fetched keep working
        # until a fetch succeeds (a rotation is still picked up then).
        return self._keys.get(kid)

    def refresh(self) -> None:
        from framework.commons.logger import logger as log

        url = Config.keycloak_jwks_url()
        with self._lock:
            try:
                response = requests.get(url, timeout=5)
                response.raise_for_status()
                self._keys = {k["kid"]: k for k in response.json().get("keys", [])}
                self._fetched_at = time.time()
                self._failed_at = 0.0
            except Exception as exc:
                self._failed_at = time.time()
                log.warning(f"jwks fetch failed from {url}: {exc}")

    def ready(self) -> bool:
        if not self._keys or self._stale():
            self.refresh()
        return bool(self._keys)


_jwks = _JwksCache()


def auth_health() -> dict[str, Any]:
    """Whether the realm's keys are reachable — surfaced on §24."""
    started = time.perf_counter()
    ok = _jwks.ready()
    return {
        "status": "healthy" if ok else "unavailable",
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
        "issuer": Config.keycloak_issuer(),
        "realm": Config.KEYCLOAK_REALM,
    }
