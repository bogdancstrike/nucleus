"""A page's blocks, cleaned, and the plain text they read as."""

from __future__ import annotations

import re
from typing import Any
from uuid import uuid4

from src.core.http.errors import ValidationError
from src.services.collaboration.docs.block_cleaning import _clean_block, _text

VIEW = "docs.view"


EDIT = "docs.edit"


#: A save by the same person this soon after their last revision rewrites it.
COALESCE_MINUTES = 10


MAX_BLOCKS = 400


MAX_TITLE = 200


MEETINGS_SPACE = "meetings"


def clean_blocks(raw: Any) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValidationError("blocks must be a list.", details={"field": "blocks"})
    if len(raw) > MAX_BLOCKS:
        raise ValidationError(f"A page holds at most {MAX_BLOCKS} blocks.", details={"field": "blocks"})
    blocks = [_clean_block(item, index) for index, item in enumerate(raw)]
    seen: set[str] = set()
    for block in blocks:
        if block["id"] in seen:
            block["id"] = f"b{uuid4().hex[:10]}"
        seen.add(block["id"])
    return blocks


_MARKS = re.compile(r"[*_`#>\[\]]")


def plain_text(title: str, blocks: list[dict[str, Any]]) -> str:
    """Everything a person could search for on the page, as one string."""
    parts = [title]
    for block in blocks:
        for key in ("text", "caption", "label"):
            if block.get(key):
                parts.append(str(block[key]))
        for item in block.get("items") or []:
            parts.append(item["text"] if isinstance(item, dict) else str(item))
        for row in block.get("rows") or []:
            parts.append(" ".join(row))
    return _MARKS.sub("", "\n".join(part for part in parts if part))[:200_000]


def _title(raw: Any) -> str:
    title = _text(raw, "title", limit=MAX_TITLE).strip()
    if not title:
        raise ValidationError("A page needs a title.", details={"field": "title"})
    return title
