"""Forms: settings, list, one form, save, remove, submissions."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import func, select

from src.core import audit
from src.core.utils.clock import iso, now
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.models.decisions.forms import FormSubmission, IntakeForm
from src.services.decisions.forms.field_checks import (
    DEFAULT_SETTINGS,
    MANAGE,
    VIEW,
    targets_catalogue,
)
from src.services.decisions.forms.field_checker import FIELD_TYPES


def _body(row: IntakeForm, *, full: bool = True) -> dict[str, Any]:
    settings = {**DEFAULT_SETTINGS, **(row.settings or {})}
    body = {
        "id": str(row.id), "name": row.name, "slug": row.slug, "description": row.description or "",
        "target": row.target, "status": row.status, "visibility": settings["visibility"],
        "submission_count": row.submission_count, "owner": row.owner.full_name if row.owner else None,
        "public_path": f"/f/{row.slug}", "updated_at": iso(row.updated_at), "created_at": iso(row.created_at),
        "field_count": len([f for f in row.fields or [] if f.get("type") != "heading"]),
    }
    if full:
        body["fields"] = row.fields or []
        body["settings"] = settings
    return body


def listing(session, args, *, principal) -> dict[str, Any]:
    principal.require(VIEW)
    clauses = [IntakeForm.deleted_at.is_(None)]
    if args.get("status"):
        clauses.append(IntakeForm.status == str(args.get("status")).upper())
    rows = session.scalars(select(IntakeForm).where(*clauses).order_by(IntakeForm.updated_at.desc())).unique().all()
    week = now() - timedelta(days=7)
    recent = dict(session.execute(
        select(FormSubmission.form_id, func.count()).where(FormSubmission.created_at >= week)
        .group_by(FormSubmission.form_id)).all())
    failed = dict(session.execute(
        select(FormSubmission.form_id, func.count()).where(FormSubmission.status == "FAILED")
        .group_by(FormSubmission.form_id)).all())
    return {
        "items": [{**_body(row, full=False), "last_week": int(recent.get(row.id, 0)),
                   "failed": int(failed.get(row.id, 0))} for row in rows],
        "targets": targets_catalogue(),
        "field_types": list(FIELD_TYPES),
        "can_manage": principal.can(MANAGE),
    }


def _row(session, ident: Any) -> IntakeForm:
    row = get_or_404(
        session,
        IntakeForm,
        parse_uuid(ident, field="form_id"),
        "That form does not exist.",
        live=True,
    )
    return row


def entry(session, ident: Any, *, principal) -> dict[str, Any]:
    principal.require(VIEW)
    return {**_body(_row(session, ident)), "targets": targets_catalogue(),
            "can_manage": principal.can(MANAGE)}


def remove(session, ident: Any, *, principal) -> dict[str, Any]:
    principal.require(MANAGE)
    row = _row(session, ident)
    row.deleted_at = now()
    row.status = "CLOSED"
    audit.record(session, action="DELETE", resource_type="intake_form", resource_id=row.id,
                 resource_label=row.name, principal=principal, message=f"removed form {row.name}")
    return {"id": str(row.id), "removed": True}
