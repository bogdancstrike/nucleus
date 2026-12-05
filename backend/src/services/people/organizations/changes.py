"""Changing an organization, and creating departments."""

from __future__ import annotations

from typing import Any

from src.core import audit, vocabulary
from src.core.http.errors import ValidationError
from src.services.people.organizations.common import (
    MANAGE_PERMISSION,
    VIEW_PERMISSION,
    _checked_name,
    _slug,
)
from src.services.people.organizations.org_summary import _people_by_organization, summarise
from src.services.people.organizations.listing_view import _organization
from src.core.utils.cleaners import string_of


def update(session, organization_id: str, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Edit a tenant's own details."""
    principal.require(VIEW_PERMISSION, MANAGE_PERMISSION)
    row = _organization(session, organization_id)

    before = {"name": row.name, "tier": row.tier, "status": row.status}
    if "name" in payload:
        row.name = _checked_name(payload.get("name"))
        row.slug = _slug(row.name)
    if "tier" in payload:
        row.tier = _one_of(payload.get("tier"), vocabulary.ORG_TIER, "tier")
    if "status" in payload:
        row.status = _one_of(payload.get("status"), vocabulary.ORG_STATUS, "status")
    for field in ("legal_name", "industry", "website", "email", "phone", "address_line", "city", "country"):
        if field in payload:
            setattr(row, field, string_of(payload.get(field), field=field).strip() or None)
    if "employee_count" in payload:
        row.employee_count = _positive(payload.get("employee_count"), "employee_count")

    audit.record(
        session,
        action="UPDATE",
        resource_type="organization",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        before=before,
        after={"name": row.name, "tier": row.tier, "status": row.status},
        message=f"edited {row.name}",
    )
    session.flush()
    return summarise(
        row,
        people=_people_by_organization(session, [row.id]).get(row.id, 0),
        # The caller holds `orgs.manage` to have got here at all.
        commercial=True,
    )


def _one_of(value: Any, allowed: tuple[str, ...], field: str) -> str:
    wanted = str(value or "").strip().upper()
    if wanted not in allowed:
        raise ValidationError(
            f"{wanted!r} is not a {field}.",
            details={"value": wanted, "allowed": list(allowed)},
        )
    return wanted


def _positive(value: Any, field: str) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field} must be a whole number.") from None
    if number < 0:
        raise ValidationError(f"{field} cannot be negative.")
    return number
