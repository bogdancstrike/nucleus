"""Renaming, moving and removing files and folders."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.files import storage
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.knowledge.files.browsing import MANAGE_PERMISSION
from src.services.knowledge.files.serializers import _file, _folder_of, _serialize
from src.core.utils.cleaners import string_of


def update(session, file_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Rename it, or move it to another folder.

    The object is *not* moved. A storage key is an address, not a path: moving
    bytes to make a tree look tidy is a copy and a delete for something no
    reader ever sees.
    """
    principal.require(MANAGE_PERMISSION)
    row = _file(session, file_id)
    before = {"name": row.name, "folder_id": str(row.folder_id) if row.folder_id else None}

    if "name" in payload:
        name = string_of(payload.get("name"), field="name").strip()
        if not name:
            raise ValidationError("A file needs a name.")
        storage.refuse_unacceptable(name, row.size_bytes or 0)
        row.name = name[:255]

    if "folder_id" in payload:
        folder = _folder_of(session, payload.get("folder_id"))
        row.folder_id = folder.id if folder else None

    session.flush()
    audit.record(
        session, action="UPDATE", resource_type="file", resource_id=row.id,
        resource_label=row.name, principal=principal, before=before,
        after={"name": row.name, "folder_id": str(row.folder_id) if row.folder_id else None},
        message=f"changed {row.name}",
    )
    return _serialize(row)


def remove(session, file_id: Any, *, principal) -> dict[str, Any]:
    """Soft-delete the record and remove the object.

    Both, in that order. A row without its bytes is a file somebody will try
    to download; bytes without a row are storage nobody can ever reclaim.
    """
    principal.require(MANAGE_PERMISSION)
    row = _file(session, file_id)
    name = row.name
    key = row.storage_key

    row.deleted_at = now()
    session.flush()
    audit.record(
        session, action="DELETE", resource_type="file", resource_id=row.id,
        resource_label=name, principal=principal,
        before={"name": name, "size_bytes": row.size_bytes},
        message=f"deleted {name}",
    )
    if key:
        storage.for_config().delete(key)
    return {"id": str(row.id), "deleted": True, "name": name}
