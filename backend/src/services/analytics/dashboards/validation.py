"""A dashboard's payload and a widget's geometry, checked."""

from __future__ import annotations

from typing import Any

from src.core import sharing
from src.core.http.errors import ValidationError
from src.models.personal import Dashboard, DashboardWidget
from src.services.analytics.dashboards.widget_catalogue import (
    SHARE_PERMISSION,
    WIDGET_KINDS,
)
from src.services.analytics.dashboards.widget_config import _config
from src.services.analytics.dashboards.widget_geometry import _geometry
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


def _validated(
    payload: dict[str, Any], *, principal, partial: bool, existing: Dashboard | None = None
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("The dashboard must be a JSON object.")

    out: dict[str, Any] = {}

    if not partial or "name" in payload:
        name = string_of(payload.get("name"), field="name").strip()
        if not name:
            raise ValidationError("A dashboard needs a name people will recognise.")
        out["name"] = name[:200]

    if "description" in payload:
        description = payload.get("description")
        out["description"] = str(description).strip()[:2000] if description else None

    if "icon" in payload:
        icon = payload.get("icon")
        out["icon"] = str(icon).strip()[:48] if icon else None

    if not partial or "scope" in payload:
        out["scope"] = sharing.scope_of(
            payload.get("scope"),
            current=existing.scope if existing else "PRIVATE",
            principal=principal,
            share_permission=SHARE_PERMISSION,
        )

    if "is_home" in payload:
        out["is_home"] = flag_of(payload.get("is_home"), field="is_home")
    elif not partial:
        out["is_home"] = False

    if "filters" in payload:
        filters = payload.get("filters")
        if filters is not None and not isinstance(filters, dict):
            raise ValidationError("filters must be an object.")
        out["filters"] = filters

    if not partial or "member_ids" in payload:
        out["member_ids"] = sharing.requested_members(payload)

    return out


def _validated_widget(
    payload: dict[str, Any],
    *,
    principal,
    partial: bool,
    columns: int,
    existing: DashboardWidget | None = None,
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("The widget must be a JSON object.")

    out: dict[str, Any] = {}

    if not partial or "kind" in payload:
        kind = string_of(payload.get("kind"), field="kind").strip().upper()
        if kind not in WIDGET_KINDS:
            raise ValidationError(
                "That is not a widget this platform can draw.",
                details={"kind": kind, "allowed": sorted(WIDGET_KINDS)},
            )
        out["kind"] = kind

    kind = out.get("kind") or (existing.kind if existing else "")

    if not partial or "title" in payload:
        title = string_of(payload.get("title"), field="title").strip()
        if not title:
            raise ValidationError("A widget needs a title, so a reader knows what it answers.")
        out["title"] = title[:200]

    if "subtitle" in payload:
        subtitle = payload.get("subtitle")
        out["subtitle"] = str(subtitle).strip()[:240] if subtitle else None

    if not partial or "config" in payload:
        out["config"] = _config(payload.get("config"), kind=kind, principal=principal)

    out.update(
        _geometry(payload, columns=columns, existing=existing, partial=partial, kind=kind)
    )
    return out
