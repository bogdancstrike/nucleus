"""Requests this process makes to addresses somebody typed in.

An automation's webhook URL is chosen by whoever edits the rule, and the
request is made from inside the deployment — next to PostgreSQL, Redis,
MinIO, Keycloak and the cloud metadata service. Checking only "http(s) with a
host" let a rule POST to any of them and read back, in the run drawer, which
ports answered: a scanner of the private network with a friendly UI.

So a target must resolve to *public* addresses only, and the connection is
made to the address that was checked (not resolved a second time), which is
what stops a DNS name from answering "public" to the check and "private" to
the connect. `OUTBOUND_ALLOW_PRIVATE` turns the check off for a deployment
whose webhooks legitimately live on its own network.
"""

from __future__ import annotations

import http.client
import ipaddress
import socket
from typing import Any
from urllib.parse import urlparse

from src.config import Config


class BlockedAddress(Exception):
    """The target resolves to an address this process will not call."""


def _private(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    mapped = getattr(address, "ipv4_mapped", None)
    if mapped is not None:
        address = mapped
    return not address.is_global or address.is_multicast


def literal_address(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    """The address a host names *without* DNS, or None for a real name.

    `inet_aton` is what the resolver itself accepts, so `2130706433`,
    `0x7f.1` and `127.1` are caught as the loopback they are.
    """
    host = host.strip("[]")
    try:
        return ipaddress.ip_address(host)
    except ValueError:
        pass
    try:
        return ipaddress.IPv4Address(socket.inet_aton(host))
    except (OSError, ValueError):
        return None


def refuse_private_host(host: str) -> None:
    """Refuse a host that is obviously internal, without resolving it.

    The save-time check: a literal private address or `localhost` can be
    refused while the rule is edited; a name is resolved at send time.
    """
    if Config.OUTBOUND_ALLOW_PRIVATE:
        return
    lowered = host.lower().rstrip(".")
    if lowered == "localhost" or lowered.endswith(".localhost"):
        raise BlockedAddress("that address is on this machine")
    address = literal_address(lowered)
    if address is not None and _private(address):
        raise BlockedAddress("that address is on a private network")


def resolve_public(host: str, port: int) -> str:
    """One address for `host`, after checking that *every* address it has is public."""
    refuse_private_host(host)
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise BlockedAddress(f"the name does not resolve ({exc.strerror or exc})") from exc
    addresses = [info[4][0] for info in infos]
    if not addresses:
        raise BlockedAddress("the name does not resolve")
    if not Config.OUTBOUND_ALLOW_PRIVATE:
        for raw in addresses:
            if _private(ipaddress.ip_address(raw.split("%")[0])):
                raise BlockedAddress("that address is on a private network")
    return addresses[0]


def post_json(url: str, body: bytes, *, timeout: float, headers: dict[str, str] | None = None) -> int:
    """POST `body` to `url`, pinned to a checked public address. Returns the status.

    One attempt, and redirects are never followed (`http.client` does not):
    a target that answers with a redirect is not the target.
    """
    parsed = urlparse(url)
    host = parsed.hostname or ""
    secure = parsed.scheme == "https"
    port = parsed.port or (443 if secure else 80)
    pinned = resolve_public(host, port)

    connection_class = http.client.HTTPSConnection if secure else http.client.HTTPConnection
    connection = connection_class(host, port, timeout=timeout)

    def _connect(address: Any, *args: Any, **kwargs: Any):
        return socket.create_connection((pinned, address[1]), *args, **kwargs)

    # `connect()` opens the socket through this hook; TLS (SNI and the
    # certificate check) still uses the host name.
    connection._create_connection = _connect  # type: ignore[attr-defined]
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"
    try:
        connection.request("POST", path, body=body, headers=headers or {})
        return connection.getresponse().status
    finally:
        connection.close()
