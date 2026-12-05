"""Rotating an API client's key: a new secret, the old one retired after a grace period."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import iso, now
from src.core.http.errors import ConflictError, NotFoundError
from src.core.utils.pagination import parse_uuid
from src.services.platform.api_clients.credentials import PERMISSION
from src.services.platform.api_clients.client_secrets import (
    ROTATION_GRACE_DAYS,
    _mint,
    credential_state,
    summarise_credential,
)
from src.services.platform.api_clients.client_access import _managed_client
from src.core.utils.cleaners import string_of


def rotate(session, client_id: str, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Mint a new credential, and give the old one a deadline.

    Not a replacement: the previous key keeps working for
    `ROTATION_GRACE_DAYS`, because a rotation that killed it the instant a new
    one was minted is an outage with extra steps — every caller holding the old
    secret fails until somebody redeploys them. And not left forever either, or
    "rotate" would just mean "mint a second key": the old one is given an
    expiry, so the deadline is real and visible.

    `rotated_from` records the chain, which is what makes "how old is the key
    this service is using" a question with an answer.
    """
    principal.require(PERMISSION)
    from datetime import timedelta

    from src.models.platform import ApiCredential

    row = _managed_client(session, client_id, principal=principal)
    replacing_id = payload.get("credential_id")
    replacing = None
    if replacing_id:
        replacing = session.get(ApiCredential, parse_uuid(str(replacing_id), field="credential_id"))
        if replacing is None or replacing.api_client_id != row.id:
            raise NotFoundError("That credential does not belong to this client.")
        if credential_state(replacing) == "REVOKED":
            raise ConflictError(
                f"{replacing.prefix}… was revoked, so there is nothing to rotate. "
                "Add a new credential instead.",
                details={"state": "REVOKED"},
            )

    plaintext, prefix, hashed = _mint()
    credential = ApiCredential(
        api_client_id=row.id,
        label=(string_of(payload.get("label"), field="label") or f"Rotated {iso(now())[:10]}").strip()[:120],
        prefix=prefix,
        secret_hash=hashed,
        status="ACTIVE",
        created_by_id=principal.user_id,
        rotated_from_id=replacing.id if replacing else None,
    )
    session.add(credential)

    deadline = None
    if replacing is not None:
        deadline = now() + timedelta(days=ROTATION_GRACE_DAYS)
        # Never pushed *out*: if the old key already expires sooner than the
        # grace period, rotating must not extend its life.
        if replacing.expires_at is None or replacing.expires_at > deadline:
            replacing.expires_at = deadline

    session.flush()
    audit.record(
        session,
        action="CREATE",
        resource_type="api_credential",
        resource_id=credential.id,
        resource_label=f"{row.name}: {credential.label}",
        principal=principal,
        after={"prefix": credential.prefix, "rotated_from": replacing.prefix if replacing else None},
        message=(
            f"rotated {row.name}"
            + (f" — {replacing.prefix}… expires {iso(deadline)[:10]}" if replacing else "")
        ),
    )
    return {
        "credential": summarise_credential(credential),
        "secret": plaintext,
        "secret_shown_once": True,
        "replaced": summarise_credential(replacing) if replacing else None,
        "grace_days": ROTATION_GRACE_DAYS if replacing else None,
    }
