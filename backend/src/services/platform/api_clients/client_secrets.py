"""Minting and hashing client secrets, and the credential's rotation state."""

from __future__ import annotations

import hashlib
import secrets
from typing import Any

from src.core.utils.clock import iso, now


#: How long a rotated-out credential keeps working.
#:
#: Not zero, because a rotation that killed the old secret the instant a new
#: one was minted is an outage with extra steps — every caller holding the old
#: key fails until it is redeployed. Not forever either, or "rotate" would mean
#: "mint a second key". Seven days is long enough for a deploy and short enough
#: to be a deadline.
ROTATION_GRACE_DAYS = 7


#: The plaintext shape. A recognisable prefix makes a leaked key greppable in
#: logs and searchable on a paste site, which is worth more than the entropy
#: those characters would have added.
SECRET_PREFIX = "nuc_"


SECRET_BYTES = 32


def _mint() -> tuple[str, str, str]:
    """A new secret: the plaintext, its prefix, and its hash.

    Returned together and *once*: the caller hands the plaintext to the person
    who asked and keeps only the hash. Nothing here can reproduce it.
    """
    plaintext = f"{SECRET_PREFIX}{secrets.token_urlsafe(SECRET_BYTES)}"
    return plaintext, plaintext[: len(SECRET_PREFIX) + 8], _hash(plaintext)


def _hash(plaintext: str) -> str:
    """The same format the seed writes, so one column has one shape.

    A plain SHA-256 because the point being demonstrated is that the plaintext
    is *not stored*. Real issuance should use a slow KDF; the column is sized
    for one.
    """
    return f"sha256${hashlib.sha256(plaintext.encode()).hexdigest()}"


def credential_state(row) -> str:
    """What a credential *is*, from its own dates rather than its column.

    `status` is a stored word and the dates are the facts; a key whose
    `expires_at` passed last Tuesday is expired whatever the column says. So
    the state is derived, and the column is not read.
    """
    if row.revoked_at is not None:
        return "REVOKED"
    if row.expires_at is not None and row.expires_at <= now():
        return "EXPIRED"
    return "ACTIVE"


def summarise_credential(row) -> dict[str, Any]:
    """One credential. Never the secret — there is nothing to send."""
    return {
        "id": str(row.id),
        "label": row.label,
        # The only part of the key that is ever shown again: enough to tell two
        # apart in a log line, not enough to use.
        "prefix": row.prefix,
        "state": credential_state(row),
        "created_at": iso(row.created_at),
        "expires_at": iso(row.expires_at),
        "last_used_at": iso(row.last_used_at),
        "revoked_at": iso(row.revoked_at),
        "rotated_from_id": str(row.rotated_from_id) if row.rotated_from_id else None,
    }
