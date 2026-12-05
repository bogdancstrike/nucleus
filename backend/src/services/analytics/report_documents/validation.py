"""A document's payload checked: page settings and blocks."""

from __future__ import annotations

from typing import Any

from src.core import sharing
from src.core.http.errors import ValidationError
from src.models.personal import ReportDocument
from src.services.analytics.report_documents.block_cleaners import CLEANERS
from src.services.analytics.report_documents.page_settings import _page
from src.services.analytics.report_documents.vocabulary import BLOCK_KINDS, MAX_BLOCKS, SHARE_PERMISSION
from src.core.utils.cleaners import string_of


def _validated(
    payload: dict[str, Any], *, principal, partial: bool, existing: ReportDocument | None = None
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("The document must be a JSON object.")

    out: dict[str, Any] = {}

    if not partial or "name" in payload:
        name = string_of(payload.get("name"), field="name").strip()
        if not name:
            raise ValidationError("A document needs a name people will recognise.")
        out["name"] = name[:200]

    if "description" in payload:
        description = payload.get("description")
        out["description"] = str(description).strip()[:2000] if description else None

    if not partial or "scope" in payload:
        out["scope"] = sharing.scope_of(
            payload.get("scope"),
            current=existing.scope if existing else "PRIVATE",
            principal=principal,
            share_permission=SHARE_PERMISSION,
        )

    if "page" in payload:
        out["page"] = _page(payload.get("page"))

    if "blocks" in payload:
        out["blocks"] = _blocks(payload.get("blocks"), principal=principal)

    if not partial or "member_ids" in payload:
        out["member_ids"] = sharing.requested_members(payload)

    return out


def _blocks(raw: Any, *, principal) -> list[dict[str, Any]]:
    """The body, checked block by block (each kind by its cleaner)."""
    if not isinstance(raw, list):
        raise ValidationError("blocks must be a list.")
    if len(raw) > MAX_BLOCKS:
        raise ValidationError(
            f"A document holds at most {MAX_BLOCKS} blocks.",
            details={"asked_for": len(raw)},
        )

    out: list[dict[str, Any]] = []
    for index, entry in enumerate(raw):
        if not isinstance(entry, dict):
            raise ValidationError("Each block must be an object.")
        kind = string_of(entry.get("kind"), field="kind").strip().upper()
        if kind not in BLOCK_KINDS:
            raise ValidationError(
                "That is not a block this platform can render.",
                details={"kind": kind, "allowed": sorted(BLOCK_KINDS)},
            )
        block: dict[str, Any] = {"id": (string_of(entry.get("id"), field="id") or f"b{index + 1}")[:48], "kind": kind}
        CLEANERS[kind](entry, block, principal)
        out.append(block)
    return out
