"""Where a request comes from: the caller's address behind trusted proxies, and the device."""

from __future__ import annotations

from flask import request


def client_address() -> str:
    """The caller's address, as far as it can be trusted.

    The *leftmost* `X-Forwarded-For` entry is whatever the caller sent, so a
    rate limit keyed on it was a rate limit anybody could reset by inventing a
    new address per request. Each trusted proxy appends the address it saw, so
    the caller is the entry `TRUSTED_PROXY_HOPS` from the right — and the
    header is only read at all when the connection itself comes from a private
    or loopback address, i.e. from a proxy rather than from the internet.
    """
    import ipaddress

    from src.config import Config

    peer = request.remote_addr or ""
    hops = max(0, int(Config.TRUSTED_PROXY_HOPS or 0))
    chain = [part.strip() for part in (request.headers.get("X-Forwarded-For") or "").split(",") if part.strip()]
    if hops and chain:
        try:
            behind_proxy = ipaddress.ip_address(peer).is_private or ipaddress.ip_address(peer).is_loopback
        except ValueError:
            behind_proxy = False
        if behind_proxy:
            return chain[-hops] if len(chain) >= hops else chain[0]
    return peer or "unknown"


def session_fingerprint() -> dict[str, str]:
    """What gets recorded on a session/audit row about *how* a call arrived."""
    agent = request.headers.get("User-Agent", "")
    address = client_address()
    ip = address if address != "unknown" else "0.0.0.0"
    return {"ip_address": ip, "user_agent": agent[:400], "device": device_of(agent)}


def device_of(agent: str) -> str:
    """What kind of thing a user agent is, in a word a person reads.

    Public because the seed needs the same answer: it had its own copy, so a
    seeded session and a real one could disagree about what "Edge" is, and the
    two would have drifted the first time either was extended.
    """
    lowered = agent.lower()
    if "iphone" in lowered or "android" in lowered:
        return "Mobile"
    if "ipad" in lowered or "tablet" in lowered:
        return "Tablet"
    if "curl" in lowered or "python" in lowered or "postman" in lowered:
        return "API client"
    for name, label in (
        ("edg", "Edge"), ("chrome", "Chrome"), ("firefox", "Firefox"), ("safari", "Safari")
    ):
        if name in lowered:
            return label
    return "Unknown"
