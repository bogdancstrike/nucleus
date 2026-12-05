"""Who may finish an upload, and the bytes it may finish with."""

from __future__ import annotations

from src.core.files import storage
from src.core.http.errors import ForbiddenError, ValidationError
from src.services.knowledge.files.browsing import UPLOADING


def _require_uploader(row, principal) -> None:
    """Only whoever started an upload may finish it.

    Otherwise anybody with `files.manage` could put their own bytes behind a
    colleague's half-finished upload — and the file would then be listed as
    the colleague's.
    """
    if row.owner_id and row.owner_id != principal.user_id and not principal.is_admin:
        raise ForbiddenError(
            "Only the person who started this upload can finish it.",
            details={"file_id": str(row.id)},
        )


def _refuse_oversized(store, row, stored) -> None:
    """Refuse (and remove) bytes larger than declared or than the platform allows.

    The limit was checked against the size the client *declared*, and the
    presigned PUT carries no length condition — so the bytes that arrived are
    checked here.
    """
    declared = int(row.size_bytes or 0)
    if row.status == UPLOADING and (
        stored.size_bytes > storage.MAX_UPLOAD_BYTES or (declared and stored.size_bytes > declared)
    ):
        store.delete(row.storage_key or "")
        raise ValidationError(
            "The file that arrived is larger than the upload allowed.",
            details={"size_bytes": stored.size_bytes, "declared": declared, "maximum": storage.MAX_UPLOAD_BYTES},
        )
