"""Signing an outbound webhook, so its receiver can tell it came from here.

When `integrations.webhook_signing_key` is set (`/admin/settings`), every
delivery carries

    X-Nucleus-Signature: t=<unix seconds>,v1=<hex HMAC-SHA256>

where the HMAC is over `"<t>." + <raw request body>` with the key. The
receiver recomputes it, compares in constant time, and refuses a `t` older
than a few minutes (a replayed delivery). The scheme is Stripe's, so existing
verifier code fits. Unset, or still the shipped placeholder, nothing is signed.
"""

from __future__ import annotations

import hashlib
import hmac
import time

from sqlalchemy import select

SETTING_KEY = "integrations.webhook_signing_key"
HEADER = "X-Nucleus-Signature"
#: The seeded default: a key everybody has read is not a signature.
PLACEHOLDER = "whsec_replace_me"


def signing_key(session) -> str | None:
    """The configured key, or None when signing is off."""
    from src.models.platform import SystemSetting

    row = session.scalar(select(SystemSetting).where(SystemSetting.key == SETTING_KEY))
    value = (row.value or {}).get("value") if row is not None else None
    if not isinstance(value, str) or not value.strip() or value.strip() == PLACEHOLDER:
        return None
    return value.strip()


def signature(key: str, body: bytes, *, at: int | None = None) -> str:
    """The header value for `body` signed with `key` at `at` (now by default)."""
    moment = int(time.time()) if at is None else int(at)
    digest = hmac.new(key.encode(), f"{moment}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={moment},v1={digest}"


def verify(key: str, body: bytes, header: str, *, tolerance: int = 300, at: int | None = None) -> bool:
    """The receiver's side, for tests and for anybody wiring one up in Python."""
    parts = dict(piece.split("=", 1) for piece in header.split(",") if "=" in piece)
    try:
        moment = int(parts.get("t", ""))
    except ValueError:
        return False
    now = int(time.time()) if at is None else int(at)
    if abs(now - moment) > tolerance:
        return False
    expected = signature(key, body, at=moment).split("v1=", 1)[1]
    return hmac.compare_digest(expected, parts.get("v1", ""))
