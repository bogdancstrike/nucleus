"""Downloading an export, and forgetting it."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.files import storage
from src.core.http.errors import ConflictError, NotFoundError
from src.services.transfer.exports.policy import PERMISSION, _expired, retention_days
from src.services.transfer.exports.reading import _row_for
from src.services.transfer.exports.forgetting import _drop


def download(session, ident: Any, *, principal) -> dict[str, Any]:
    """A URL for the file, signed so the bytes do not pass through here.

    Four things have to be true, and each is checked rather than assumed: the
    export is mine, it succeeded, it has not expired, and the object is
    actually in storage. The last one is not paranoia — an artefact can be
    removed from the bucket by anything with access to it, and a signed URL to
    a missing object is a download that fails with the wrong error.
    """
    principal.require(PERMISSION)
    row = _row_for(session, ident, principal=principal)
    result = row.result or {}

    if row.status != "SUCCEEDED":
        raise ConflictError(
            f"That export is {row.status.lower()}; there is no file yet.",
            details={"status": row.status, "reference": row.reference},
        )

    key = str(result.get("artifact") or "")
    days = retention_days(session)
    if _expired(row, days):
        # Discovered here, so dropped here. There is no sweeper in this stack
        # and pretending otherwise would leave the bytes forever.
        _drop(session, row, note=f"expired after {days} days")
        session.commit()
        raise ConflictError(
            f"That export's file was kept for {days} days and has expired. "
            "Request it again to get a fresh one.",
            details={"reference": row.reference, "retention_days": days, "expired": True},
        )

    store = storage.for_config()
    if not key or store.stat(key) is None:
        _drop(session, row, note="artefact is not in storage")
        session.commit()
        raise NotFoundError(
            "That export's file is no longer in storage. Request it again.",
            details={"reference": row.reference},
        )

    signed = store.download_url(key, filename=str(result.get("filename") or f"{row.reference}"))
    # Recorded because it is the moment a copy of the data leaves: the queue
    # entry says somebody asked, and only this says somebody fetched.
    audit.record(
        session,
        action="export.download",
        resource_type="export",
        resource_id=row.id,
        resource_label=row.reference,
        principal=principal,
        metadata={"rows": result.get("rows"), "size_bytes": result.get("size_bytes")},
    )
    session.commit()

    return {
        "url": signed.url,
        "method": signed.method,
        "expires_in": signed.expires_in,
        "filename": result.get("filename"),
        "content_type": result.get("content_type"),
        "size_bytes": result.get("size_bytes"),
        "rows": result.get("rows"),
    }
