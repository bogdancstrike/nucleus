"""Creating, renaming and removing collections, and the file folder each one owns."""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import func, select

from src.core import audit, sharing
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.knowledge.collections.access import (
    KIND,
    MANAGE_PERMISSION,
    ROOT_FOLDER,
    USE_PERMISSION,
    _owned,
)
from src.services.knowledge.collections.collection_rows import COLORS
from src.services.knowledge.collections.library import detail
from src.core.utils.cleaners import string_of


def create(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    from src.models.content.knowledge import KnowledgeCollection

    principal.require(USE_PERMISSION, MANAGE_PERMISSION)
    payload = payload if isinstance(payload, dict) else {}
    name = _name(payload.get("name"))
    scope = sharing.scope_of(payload.get("scope"), principal=principal)
    folder = _folder_for(session, name, principal)
    count = session.scalar(select(func.count()).select_from(KnowledgeCollection)) or 0
    row = KnowledgeCollection(
        name=name,
        description=string_of(payload.get("description"), field="description").strip()[:2000] or None,
        scope=scope,
        color=_color(payload.get("color"), default=COLORS[count % len(COLORS)]),
        owner_id=principal.user_id,
        organization_id=principal.organization_id,
        folder_id=folder.id,
    )
    session.add(row)
    session.flush()
    if scope == "SHARED":
        sharing.replace_members(session, KIND, row.id, sharing.requested_members(payload),
                                principal=principal, owner_id=row.owner_id, share_permission="")
    audit.record(session, action="CREATE", resource_type="knowledge_collection",
                 resource_id=row.id, resource_label=row.name, principal=principal,
                 after={"name": row.name, "scope": scope}, message=f"created collection {row.name}")
    session.flush()
    return detail(session, row.id, principal=principal)


def update(session, ident: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(USE_PERMISSION, MANAGE_PERMISSION)
    row = _owned(session, ident, principal)
    payload = payload if isinstance(payload, dict) else {}
    before = {"name": row.name, "scope": row.scope, "description": row.description}
    if "name" in payload:
        row.name = _name(payload.get("name"))
    if "description" in payload:
        row.description = string_of(payload.get("description"), field="description").strip()[:2000] or None
    if "color" in payload:
        row.color = _color(payload.get("color"), default=row.color or COLORS[0])
    if "scope" in payload:
        row.scope = sharing.scope_of(payload.get("scope"), current=row.scope, principal=principal)
    if "member_ids" in payload:
        sharing.replace_members(session, KIND, row.id, sharing.requested_members(payload),
                                principal=principal, owner_id=row.owner_id, share_permission="")
    session.flush()
    audit.record(session, action="UPDATE", resource_type="knowledge_collection",
                 resource_id=row.id, resource_label=row.name, principal=principal,
                 before=before, after={"name": row.name, "scope": row.scope,
                                       "description": row.description},
                 message=f"updated collection {row.name}", activity=False)
    return detail(session, row.id, principal=principal)


def remove(session, ident: Any, *, principal) -> dict[str, Any]:
    """Soft-delete the collection. Its files stay in the file manager."""
    principal.require(USE_PERMISSION, MANAGE_PERMISSION)
    row = _owned(session, ident, principal)
    row.deleted_at = now()
    session.flush()
    audit.record(session, action="DELETE", resource_type="knowledge_collection",
                 resource_id=row.id, resource_label=row.name, principal=principal,
                 before={"name": row.name}, message=f"removed collection {row.name}")
    return {"id": str(row.id), "deleted": True}


def _name(value: Any) -> str:
    name = str(value or "").strip()
    if not name:
        raise ValidationError("A collection needs a name.", details={"field": "name"})
    if len(name) > 160:
        raise ValidationError("A collection name is at most 160 characters.", details={"field": "name"})
    return name


def _color(value: Any, *, default: str) -> str:
    text = str(value or "").strip()
    return text if re.fullmatch(r"#[0-9A-Fa-f]{6}", text) else default


def _folder_for(session, name: str, principal):
    """`/Knowledge/<name>` in the file manager, made on first use."""
    from src.models.content import Folder

    root = session.scalars(
        select(Folder).where(Folder.path == f"/{ROOT_FOLDER}", Folder.deleted_at.is_(None))
    ).first()
    if root is None:
        root = Folder(name=ROOT_FOLDER, path=f"/{ROOT_FOLDER}", organization_id=principal.organization_id,
                      owner_id=principal.user_id, is_shared=True, color="#7C3AED")
        session.add(root)
        session.flush()
    clean = re.sub(r"[/\\]+", "-", name).strip()[:150] or "Collection"
    path, suffix = f"/{ROOT_FOLDER}/{clean}", 1
    while session.scalar(select(func.count()).select_from(Folder)
                         .where(Folder.path == path, Folder.deleted_at.is_(None))):
        suffix += 1
        path = f"/{ROOT_FOLDER}/{clean} ({suffix})"
    folder = Folder(name=path.rsplit("/", 1)[1], path=path, parent_id=root.id,
                    organization_id=principal.organization_id, owner_id=principal.user_id)
    session.add(folder)
    session.flush()
    return folder
