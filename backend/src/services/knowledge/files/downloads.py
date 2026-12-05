"""A short-lived link to a stored file, presented safely (inline only for safe types)."""

from __future__ import annotations

from typing import Any

from src.core.files import storage
from src.core.utils.clock import now
from src.core.http.errors import ConflictError, NotFoundError
from src.services.knowledge.files.browsing import READY, VIEW_PERMISSION
from src.services.knowledge.files.serializers import _file, _serialize


def download_url(
    session, file_id: Any, *, principal, inline: bool = False
) -> dict[str, Any]:
    """A URL the browser follows itself, and a record that it was asked for.

    `inline` asks for the same object framed for *showing* rather than saving
    (§20) — an image in a pane, a PDF in a frame, a text file read in place.
    One word of the response's disposition, not a second copy of the bytes and
    not a second endpoint: a preview that went through the API would put a
    400 MB file back on a worker, which is the thing presigned URLs exist to
    avoid.
    """
    principal.require(VIEW_PERMISSION)
    row = _file(session, file_id)
    if row.status != READY:
        raise ConflictError(
            "That file is still uploading.", details={"status": row.status},
        )

    store = storage.for_config()
    if store.stat(row.storage_key or "") is None:
        # The row is here and the object is not. Said plainly rather than
        # handing out a URL that 404s somewhere else.
        raise NotFoundError(
            "The record is here but the file is not in storage.",
            details={"file_id": str(row.id), "key": row.storage_key},
        )

    signed = store.download_url(row.storage_key or "", filename=row.name, inline=inline)
    # A preview is a *look*, not a download: counting it would make the number
    # beside a file the number of times somebody glanced at it, and the column
    # is called `download_count`.
    if not inline:
        row.download_count = (row.download_count or 0) + 1
    row.last_accessed_at = now()
    session.flush()

    return {
        "file": _serialize(row),
        "download": {
            "url": signed.url,
            "method": signed.method,
            "expires_in": signed.expires_in,
        },
    }
