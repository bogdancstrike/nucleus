"""Validating a template's fields: title, checklist, schedule and assignment."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from src.core.http.errors import ValidationError
from src.services.records import writes as record_writes
from src.core.utils.cleaners import string_of


def _checklist(raw: Any) -> list[dict[str, Any]]:
    if raw in (None, ""):
        return []
    if not isinstance(raw, list):
        raise ValidationError("A checklist is a list of steps.", details={"checklist": raw})
    items = []
    for item in raw[: record_writes.MAX_ITEMS]:
        text = item.get("text") if isinstance(item, dict) else item
        text = str(text or "").strip()[: record_writes.MAX_ITEM_CHARS]
        if text:
            items.append({"text": text, "done": False})
    return items


def _apply_fields(row, body: dict[str, Any], *, creating: bool) -> None:
    from src.core import vocabulary

    if creating or "name" in body:
        name = string_of(body.get("name"), field="name").strip()
        if not name:
            raise ValidationError("A template needs a name.", details={"field": "name"})
        row.name = name[:120]
    if creating or "title" in body:
        title = (string_of(body.get("title"), field="title") or body.get("name") or "").strip()
        if not title:
            raise ValidationError("A template needs the title its tasks get.", details={"field": "title"})
        row.title = title[:240]
    if "description" in body:
        row.description = body.get("description") or None
    if "kind" in body or creating:
        kind = (string_of(body.get("kind"), field="kind") or "TASK").upper()
        if kind not in vocabulary.TASK_KIND:
            raise ValidationError(f"{kind} is not a kind of task.", details={"field": "kind"})
        row.kind = kind
    if "priority" in body or creating:
        priority = (string_of(body.get("priority"), field="priority") or "NORMAL").upper()
        if priority not in vocabulary.PRIORITY:
            raise ValidationError(f"{priority} is not a priority.", details={"field": "priority"})
        row.priority = priority
    for name, top in (("estimate_hours", 10_000), ("story_points", 999)):
        if name in body:
            raw = body.get(name)
            if raw in (None, ""):
                setattr(row, name, None)
                continue
            try:
                value = Decimal(str(raw))
            except Exception as exc:  # noqa: BLE001
                raise ValidationError(f"{name.replace('_', ' ')} must be a number.", details={"field": name}) from exc
            if value < 0 or value > top:
                raise ValidationError(f"{name.replace('_', ' ')} is out of range.", details={"field": name})
            setattr(row, name, value)
    if "checklist" in body:
        row.checklist = _checklist(body.get("checklist")) or None
    if "labels" in body:
        labels = body.get("labels") or []
        if not isinstance(labels, list):
            raise ValidationError("Labels are a list.", details={"field": "labels"})
        row.labels = [str(item)[:48] for item in labels][:12] or None
    if "cover_color" in body:
        row.cover_color = (string_of(body.get("cover_color"), field="cover_color")[:16]) or None
    if "due_in_days" in body:
        raw = body.get("due_in_days")
        if raw in (None, ""):
            row.due_in_days = None
        else:
            try:
                days = int(raw)
            except (TypeError, ValueError) as exc:
                raise ValidationError("Due in is a number of days.", details={"field": "due_in_days"}) from exc
            if days < 0 or days > 3650:
                raise ValidationError("Due in is between 0 and 3650 days.", details={"field": "due_in_days"})
            row.due_in_days = days
