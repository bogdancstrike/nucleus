"""The file manager (§20).

Presigned-URL-first: this module hands out URLs and records what happened, and
the bytes go straight between the browser and object storage. See
`services/files.py` for why the upload is two phases, and `core/files/storage.py`
for the interface that makes MinIO and S3 the same code path.

The one endpoint that *does* move bytes is `blob`, and it exists only for the
local-directory store — the fallback that lets `python main.py` work with
nothing else running. Against object storage it is never called, and it says
so rather than pretending to own keys it has never seen. Its credential is the
signature in the URL, because a browser following a link cannot add a header.
"""

from __future__ import annotations

from typing import Any

from src.api.handler import Call, endpoint
from src.core.auth import json_body, me, requires
from src.core.data.db import session_scope
from src.services.knowledge import files as service


@requires("files.view")
@endpoint
def tree(call: Call):
    """Every folder, what is in it, and what this reader may do."""
    with session_scope() as session:
        return service.tree(session, principal=me()), 200


@requires("files.view")
@endpoint
def collection(call: Call):
    """The files in one folder, or a place to put a new one."""
    method = call.method
    with session_scope() as session:
        if method == "POST":
            return service.begin_upload(session, call.body, principal=me()), 201
        args = call.args
        return service.listing(session, args, principal=me()), 200


@requires("files.view")
def item(app=None, operation: str = "", request=None, file_id: str = "", **kwargs: Any):
    """One file: rename it, move it, or remove it."""
    identifier = file_id or str(kwargs.get("file_id") or "")
    method = (request.method if request is not None else "GET").upper()
    with session_scope() as session:
        principal = me()
        if method == "PUT":
            return service.update(session, identifier, json_body(), principal=principal), 200
        if method == "DELETE":
            return service.remove(session, identifier, principal=principal), 200
        # `?inline=true` asks for the same object framed for showing rather
        # than saving — the preview pane (§20, §64).
        inline = str((request.args.get("inline") if request is not None else "") or "").lower() in (
            "1",
            "true",
            "yes",
        )
        return (
            service.download_url(session, identifier, principal=principal, inline=inline),
            200,
        )


@requires("files.manage")
@endpoint
def confirm(call: Call, file_id: str = ""):
    """The bytes are there — checked, not taken on trust."""
    identifier = file_id
    with session_scope() as session:
        return service.confirm_upload(session, identifier, principal=me()), 200


@requires("files.manage")
def content(app=None, operation: str = "", request=None, file_id: str = "", **kwargs: Any):
    """The upload's bytes, through the API — when storage refused the browser."""
    from src.config import Config

    identifier = file_id or str(kwargs.get("file_id") or "")
    limit = Config.MAX_UPLOAD_MB * 1024 * 1024
    data = request.stream.read(limit + 1) if request is not None else b""
    with session_scope() as session:
        return service.receive_bytes(session, identifier, data, principal=me()), 200


@requires("files.view")
@endpoint
def folders(call: Call):
    """Create a folder."""
    with session_scope() as session:
        return service.create_folder(session, call.body, principal=me()), 201


@requires("files.manage")
@endpoint
def folder(call: Call, folder_id: str = ""):
    """Remove an empty folder."""
    identifier = folder_id
    with session_scope() as session:
        return service.remove_folder(session, identifier, principal=me()), 200
