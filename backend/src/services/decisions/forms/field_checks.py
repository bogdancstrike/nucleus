"""Form vocabulary, the dataset a form writes, and its fields checked."""

from __future__ import annotations

import re
from typing import Any

from src.core.http.errors import ValidationError
from src.services.decisions.forms.field_checker import _FieldChecker

MANAGE = "forms.manage"


VIEW = "records.view"


STATUSES = ("DRAFT", "PUBLISHED", "CLOSED")


TARGETS = ("ticket", "customer", "task", "project", "order", "device")


SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,78}[a-z0-9]$")


EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


MAX_FIELDS = 60


MAX_FILE_BYTES = 3 * 1024 * 1024


CHALLENGE_TTL = 2 * 60 * 60


REFERENCE_PREFIX = "SUB"


DEFAULT_SETTINGS: dict[str, Any] = {
    "visibility": "PUBLIC",
    "confirmation": "Thank you — we have received your request.",
    "notify_user_ids": [],
    "captcha": True,
    "rate_limit_per_hour": 10,
    "defaults": {},
    "submit_label": "Send",
}


def _writable(target: str) -> dict[str, Any]:
    from src.services.records.explorer import resources

    resource = resources().get(target)
    if resource is None or resource.identity is None:
        raise ValidationError(f"Forms cannot create {target!r} records.", details={"field": "target"})
    return {spec.name: spec for spec in resource.editable}


def targets_catalogue() -> list[dict[str, Any]]:
    from src.services.records.explorer import resources

    out = []
    for key in TARGETS:
        resource = resources().get(key)
        if resource is None or resource.identity is None:
            continue
        fields = []
        for spec in resource.editable:
            field = resource.fields.by_name.get(spec.name)
            if field is None or field.kind == "json":
                continue
            fields.append({"name": spec.name, "label": field.title, "kind": field.kind,
                           "required": spec.required, "choices": list(field.choices),
                           "references": resource.writability(spec.name).get("references", "")})
        out.append({"key": key, "label": resource.label, "fields": fields})
    return out


def _checked_fields(target: str, raw: Any) -> list[dict[str, Any]]:
    if not isinstance(raw, list):
        raise ValidationError("fields must be a list.", details={"field": "fields"})
    if len(raw) > MAX_FIELDS:
        raise ValidationError(f"At most {MAX_FIELDS} fields.", details={"field": "fields"})
    checker = _FieldChecker(_writable(target))
    return [checker.check(index, item) for index, item in enumerate(raw)]
