"""Saving a form: settings, slug and the checks before it may be published."""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.models.decisions.forms import IntakeForm
from src.services.decisions.forms.field_checks import (
    DEFAULT_SETTINGS,
    MANAGE,
    SLUG,
    STATUSES,
    TARGETS,
    _checked_fields,
    _writable,
)
from src.services.decisions.forms.forms_admin import _row, entry
from src.core.utils.cleaners import string_of


def _checked_settings(raw: Any, current: dict[str, Any] | None) -> dict[str, Any]:
    merged = {**DEFAULT_SETTINGS, **(current or {}), **(raw if isinstance(raw, dict) else {})}
    if merged["visibility"] not in ("PUBLIC", "INTERNAL"):
        raise ValidationError("visibility is PUBLIC or INTERNAL.", details={"field": "settings.visibility"})
    try:
        merged["rate_limit_per_hour"] = max(1, min(1000, int(merged["rate_limit_per_hour"])))
    except (TypeError, ValueError) as exc:
        raise ValidationError("The rate limit is a number per hour.",
                              details={"field": "settings.rate_limit_per_hour"}) from exc
    merged["notify_user_ids"] = [str(parse_uuid(item, field="notify_user_ids"))
                                 for item in merged.get("notify_user_ids") or []]
    merged["captcha"] = bool(merged["captcha"])
    merged["confirmation"] = str(merged.get("confirmation") or DEFAULT_SETTINGS["confirmation"])[:1000]
    merged["submit_label"] = str(merged.get("submit_label") or "Send")[:40]
    if not isinstance(merged.get("defaults"), dict):
        raise ValidationError("defaults must be an object.", details={"field": "settings.defaults"})
    return merged


def _slug_from(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60] or "form"
    return slug if len(slug) >= 3 else f"{slug}-form"


def save(session, payload: dict[str, Any], *, principal, ident: Any = None) -> dict[str, Any]:
    principal.require(MANAGE)
    row = _row(session, ident) if ident else IntakeForm(owner_id=principal.user_id, status="DRAFT",
                                                         submission_count=0)
    name = string_of(payload.get("name", row.name or ""), field="name").strip()
    if not name:
        raise ValidationError("Give the form a name.", details={"field": "name"})
    row.name = name[:160]
    row.description = string_of(payload.get("description", row.description or ""), field="description").strip() or None
    target = string_of(payload.get("target", row.target or "ticket"), field="target")
    if target not in TARGETS:
        raise ValidationError("Choose what the form creates.", details={"field": "target", "allowed": TARGETS})
    row.target = target
    slug = (string_of(payload.get("slug"), field="slug") or row.slug or _slug_from(name)).strip().lower()
    if not SLUG.match(slug):
        raise ValidationError("The address may use lowercase letters, digits and dashes.",
                              details={"field": "slug"})
    clash = session.scalar(select(IntakeForm.id).where(IntakeForm.slug == slug, IntakeForm.id != row.id))
    if clash:
        raise ConflictError("Another form already uses that address.", details={"field": "slug"})
    row.slug = slug
    row.fields = _checked_fields(target, payload.get("fields", row.fields or []))
    row.settings = _checked_settings(payload.get("settings"), row.settings)
    status = string_of(payload.get("status", row.status or "DRAFT"), field="status").upper()
    if status not in STATUSES:
        raise ValidationError("Unknown status.", details={"field": "status"})
    if status == "PUBLISHED":
        _refuse_unpublishable(row)
    row.status = status
    if not ident:
        session.add(row)
    session.flush()
    audit.record(session, action="CONFIGURATION_CHANGE" if ident else "CREATE", resource_type="intake_form",
                 resource_id=row.id, resource_label=row.name, principal=principal,
                 after={"status": row.status, "fields": len(row.fields or [])},
                 message=f"saved form {row.name}")
    return entry(session, row.id, principal=principal)


def _refuse_unpublishable(row: IntakeForm) -> None:
    writable = _writable(row.target)
    mapped = {field.get("map_to") for field in row.fields or []}
    defaults = set(((row.settings or {}).get("defaults") or {}).keys())
    missing = [name for name, spec in writable.items() if spec.required and name not in mapped | defaults]
    if missing:
        raise ValidationError(
            f"Map a field to {', '.join(missing)} before publishing — the record needs it.",
            details={"field": "fields", "missing": missing},
        )
