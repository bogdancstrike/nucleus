"""Cleaning a public form's answers against its fields, uploads included."""

from __future__ import annotations

import base64
import hashlib
import re
from typing import Any

from sqlalchemy import select

from src.core.errors import ValidationError
from src.models.forms import IntakeForm
from src.services.decisions.forms.field_checks import EMAIL, MAX_FILE_BYTES


def _visible(field: dict[str, Any], answers: dict[str, Any]) -> bool:
    rule = field.get("visible_when")
    if not rule:
        return True
    value = answers.get(rule["field"])
    expected = rule.get("equals")
    if isinstance(value, list):
        return expected in value
    return value == expected if expected not in (None, "") else bool(value)


def _clean_answers(session, form: IntakeForm, raw: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    answers: dict[str, Any] = {}
    files: list[dict[str, Any]] = []
    problems: dict[str, str] = {}
    for field in form.fields or []:
        if field["type"] == "heading":
            continue
        if not _visible(field, answers):
            continue
        value = raw.get(field["id"])
        empty = value in (None, "", []) or (isinstance(value, dict) and not value.get("data"))
        if empty:
            if field.get("required"):
                problems[field["id"]] = f"{field['label']} is required."
            continue
        kind = field["type"]
        if kind == "email" and not EMAIL.match(str(value)):
            problems[field["id"]] = "That does not look like an email address."
        elif kind == "number":
            try:
                value = float(value)
                value = int(value) if value.is_integer() else value
            except (TypeError, ValueError):
                problems[field["id"]] = "A number is needed."
        elif kind == "rating":
            try:
                value = int(value)
                if not 1 <= value <= int(field.get("max") or 5):
                    raise ValueError
            except (TypeError, ValueError):
                problems[field["id"]] = "Choose a rating."
        elif kind == "select" and str(value) not in field.get("options", []):
            problems[field["id"]] = "Choose one of the options."
        elif kind == "multiselect":
            value = [str(item) for item in (value if isinstance(value, list) else [value])]
            if any(item not in field.get("options", []) for item in value):
                problems[field["id"]] = "Choose from the options."
        elif kind == "file":
            stored = _store_file(form, value)
            if isinstance(stored, str):
                problems[field["id"]] = stored
            else:
                files.append({"field": field["id"], **stored})
                value = stored["name"]
        elif kind in ("text", "textarea", "email", "date"):
            value = str(value)[: 5000 if kind == "textarea" else 500]
        answers[field["id"]] = value
    if problems:
        raise ValidationError("Some answers need another look.", details={"fields": problems})
    return answers, files


def _store_file(form: IntakeForm, value: Any) -> dict[str, Any] | str:
    from src.core import storage

    if not isinstance(value, dict):
        return "Attach a file."
    name = str(value.get("name") or "attachment")[:180]
    data = str(value.get("data") or "")
    if "," in data:
        data = data.split(",", 1)[1]
    try:
        blob = base64.b64decode(data, validate=True)
    except (ValueError, TypeError):
        return "The file could not be read."
    if len(blob) > MAX_FILE_BYTES:
        return f"Files may be at most {MAX_FILE_BYTES // (1024 * 1024)} MB."
    try:
        storage.refuse_unacceptable(name, len(blob))
    except ValidationError as exc:
        return exc.message
    key = storage.key_for("forms", str(form.id), hashlib.sha256(blob).hexdigest()[:24],
                          re.sub(r"[^A-Za-z0-9._-]", "_", name))
    stored = storage.for_config().put(key, blob, content_type=storage.content_type_for(name))
    return {"name": name, "key": stored.key, "size": stored.size_bytes}
