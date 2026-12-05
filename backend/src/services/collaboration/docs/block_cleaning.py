"""Cleaning one block of a page: kind, tone, text and its children."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


MAX_TEXT = 20_000


BLOCK_KINDS: tuple[str, ...] = (
    "heading", "text", "list", "checklist", "quote", "code", "callout", "image",
    "table", "divider", "chart", "report", "record", "action",
)


TONES = ("info", "success", "warning", "danger")


def _text(raw: Any, field: str, *, limit: int = MAX_TEXT) -> str:
    value = "" if raw is None else str(raw)
    if len(value) > limit:
        raise ValidationError(f"{field} is at most {limit} characters.", details={"field": field})
    return value


def _clean_block(raw: Any, index: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValidationError("Each block must be an object.", details={"block": index})
    kind = string_of(raw.get("kind"), field="kind").lower()
    if kind not in BLOCK_KINDS:
        raise ValidationError(
            f"Block {index + 1} is not a kind the editor knows.",
            details={"block": index, "kind": kind, "allowed": list(BLOCK_KINDS)},
        )
    block: dict[str, Any] = {"id": (string_of(raw.get("id"), field="id") or f"b{uuid4().hex[:10]}")[:40], "kind": kind}
    where = f"block {index + 1}"
    if kind in ("heading", "text", "quote", "callout", "code"):
        block["text"] = _text(raw.get("text"), where)
    if kind == "heading":
        level = raw.get("level") or 2
        block["level"] = level if level in (1, 2, 3) else 2
    if kind == "code":
        block["language"] = _text(raw.get("language") or "", where, limit=24)
    if kind == "callout":
        tone = string_of(raw.get("tone"), field="tone") or "info"
        block["tone"] = tone if tone in TONES else "info"
    if kind == "list":
        items = raw.get("items") or []
        if not isinstance(items, list):
            raise ValidationError(f"{where}: items must be a list.", details={"block": index})
        block["items"] = [_text(item, where, limit=2000) for item in items[:200]]
        block["ordered"] = flag_of(raw.get("ordered"), field="ordered")
    if kind == "checklist":
        items = raw.get("items") or []
        if not isinstance(items, list):
            raise ValidationError(f"{where}: items must be a list.", details={"block": index})
        block["items"] = [
            {"text": _text((item or {}).get("text"), where, limit=2000), "done": bool((item or {}).get("done"))}
            for item in items[:200]
            if isinstance(item, dict)
        ]
    if kind == "table":
        rows = raw.get("rows") or []
        if not isinstance(rows, list) or not all(isinstance(row, list) for row in rows):
            raise ValidationError(f"{where}: rows must be a list of lists.", details={"block": index})
        block["rows"] = [[_text(cell, where, limit=1000) for cell in row[:12]] for row in rows[:100]]
        block["header"] = flag_of(raw.get("header"), field="header", default=True)
    if kind == "image":
        block["file_id"] = str(parse_uuid(raw["file_id"], field="file_id")) if raw.get("file_id") else None
        block["caption"] = _text(raw.get("caption"), where, limit=400)
    if kind in ("chart", "report"):
        # The report builder's own block shape, kept as it arrived: the
        # analysis compiler checks the question when it is drawn.
        for key in ("entity", "dimension", "granularity", "stack", "aggregation", "measure",
                    "period", "chart", "show", "caption", "report_id"):
            if raw.get(key) not in (None, ""):
                block[key] = _text(raw.get(key), where, limit=400)
        if isinstance(raw.get("filters"), dict):
            block["filters"] = {str(k)[:64]: v for k, v in list(raw["filters"].items())[:20]}
    if kind == "record":
        block["resource_type"] = _text(raw.get("resource_type"), where, limit=48)
        block["resource_id"] = str(parse_uuid(raw.get("resource_id"), field="resource_id"))
        block["label"] = _text(raw.get("label"), where, limit=240)
    if kind == "action":
        block["text"] = _text(raw.get("text"), where, limit=500)
        block["assignee_id"] = (
            str(parse_uuid(raw["assignee_id"], field="assignee_id")) if raw.get("assignee_id") else None
        )
        due = raw.get("due_date")
        block["due_date"] = str(due)[:10] if due else None
        block["task_id"] = str(parse_uuid(raw["task_id"], field="task_id")) if raw.get("task_id") else None
        block["done"] = flag_of(raw.get("done"), field="done")
    return block
