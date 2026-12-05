"""Keeping credentials out of request logs: share/webhook tokens in paths, signatures in queries."""

from __future__ import annotations

import re


#: Public routes whose path segment *is* the credential: a share link's token
#: and a webhook trigger's token. Logged in full, they were readable — and
#: usable — by anyone with `logs.view`.
_SECRET_SEGMENT = re.compile(r"(/public/(?:dashboards|automations/hooks)/)([^/?#]+)")


#: Query parameters that carry a credential.
_SECRET_PARAMETERS = frozenset({"signature", "token", "access_token", "api_key", "key_secret"})


def redact_path(path: str) -> str:
    """The path with any credential segment cut to a recognisable stub."""
    return _SECRET_SEGMENT.sub(lambda m: f"{m.group(1)}{m.group(2)[:4]}…", path)


def redact_query(query: str) -> str:
    """The query string with credential parameters' values removed."""
    if not query:
        return query
    parts = []
    for part in query.split("&"):
        name, sep, _value = part.partition("=")
        parts.append(f"{name}=…" if sep and name.lower() in _SECRET_PARAMETERS else part)
    return "&".join(parts)
