"""The Redis relay: fan-out between workers, and the live channel's health."""

from __future__ import annotations

import json
import threading
from typing import Any

from src.config import Config
from src.services.collaboration.live import (
    CHANNEL,
    EVERYONE,
    ORIGIN,
    _deliver_locally,
    _deliver_to_everyone,
    _subscribers,
    connection_count,
)


_relay_started = False


def relay(body: dict[str, Any]) -> int:
    """Deliver one message another worker published."""
    if body.get("origin") == ORIGIN:
        return 0
    if body["user_id"] == EVERYONE:
        return _deliver_to_everyone(body["payload"])
    return _deliver_locally(body["user_id"], body["payload"])


def start_relay() -> bool:
    """Listen for messages other workers published, once per process.

    Returns whether the relay is running, so a health check can say whether
    cross-worker delivery is actually available rather than assuming it.
    """
    global _relay_started
    from framework.commons.logger import logger as log

    if _relay_started:
        return True

    from src.core.data import cache

    client = cache.client()
    if client is None:
        log.info("live: no cache, so delivery is same-worker only", "yellow")
        return False

    def _run() -> None:
        try:
            pubsub = client.pubsub(ignore_subscribe_messages=True)
            pubsub.subscribe(CHANNEL)
            for message in pubsub.listen():
                try:
                    relay(json.loads(message["data"]))
                except Exception as exc:  # pragma: no cover - a malformed message
                    log.warning(f"live: could not relay a message: {exc}")
        except Exception as exc:  # pragma: no cover - connection lost
            global _relay_started
            _relay_started = False
            log.warning(f"live: relay stopped, delivery is local until restart: {exc}")

    thread = threading.Thread(target=_run, name="nucleus-live-relay", daemon=True)
    thread.start()
    _relay_started = True
    log.info("live: cross-worker relay listening", "green")
    return True


def health() -> dict[str, Any]:
    return {
        "connections": connection_count(),
        "users": len(_subscribers),
        "cross_worker_relay": _relay_started,
        "enabled": Config.CACHE_ENABLED,
    }
