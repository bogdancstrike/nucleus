"""A flag as the admin list shows it: its controls, state and targeting."""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import iso
from src.core.http.errors import ValidationError
from src.models.platform import FeatureFlag
from src.services.platform.settings.flag_state import is_on


def _flag(row: FeatureFlag, principal, *, on_for_me: bool | None = None) -> dict[str, Any]:
    from src.core.runtime.feature_catalogue import FEATURES_BY_KEY

    user_id = getattr(principal, "user_id", None)
    role_code = getattr(principal, "role_code", None)
    feature = FEATURES_BY_KEY.get(row.key)
    if on_for_me is None:
        on_for_me = is_on(
            row,
            user_id=user_id,
            role_code=role_code,
            groups=tuple(getattr(principal, "groups", ()) or ()),
            organization_id=getattr(principal, "organization_id", None),
        )
    return {
        "key": row.key,
        "name": row.name,
        "description": row.description,
        "enabled": bool(row.enabled),
        "environment": row.environment,
        "stage": row.stage,
        "rollout_percentage": int(row.rollout_percentage or 0),
        "target_roles": list(row.target_roles or []),
        "target_user_ids": list(row.target_user_ids or []),
        "target_group_ids": list(row.target_group_ids or []),
        "target_organization_ids": list(row.target_organization_ids or []),
        "experimental": bool(row.experimental),
        "last_toggled_at": iso(row.last_toggled_at),
        "updated_at": iso(row.updated_at),
        # The answer to "it is enabled but I do not have it" — computed by the
        # same function the API would use to gate anything.
        "on_for_me": on_for_me,
        # And whether that is *because* of the percentage, so the number on
        # screen explains the answer beside it rather than contradicting it.
        "partial": bool(row.enabled and 0 < int(row.rollout_percentage or 0) < 100),
        # What the catalogue says about it: where it lives, what it needs and
        # what it controls. A flag the catalogue does not know is an
        # installation's own, and controls only what reads it.
        "area": feature.area if feature else "custom",
        "requires": list(feature.requires) if feature else [],
        "default_on": feature.default_on if feature else False,
        "in_catalogue": feature is not None,
        "controls": _controls(row.key),
    }


def _controls(key: str) -> dict[str, Any]:
    from src.core.runtime import features
    from src.core.runtime.feature_catalogue import FEATURES, FEATURES_BY_KEY

    feature = FEATURES_BY_KEY.get(key)
    if feature is None:
        return {"routes": [], "nav": [], "components": [], "endpoints": [], "jobs": [], "live": [],
                "payload_rules": [], "dependents": []}
    return {
        "routes": list(feature.routes),
        "nav": list(feature.nav),
        "components": list(feature.components),
        "endpoints": features.endpoints_of(key),
        "jobs": list(feature.jobs),
        "live": list(feature.live),
        "payload_rules": list(feature.payload_rules),
        # Turning a parent off takes these with it.
        "dependents": [other.key for other in FEATURES if key in other.requires],
    }


def _flag_state(row: FeatureFlag) -> dict[str, Any]:
    return {
        "enabled": bool(row.enabled),
        "rollout_percentage": int(row.rollout_percentage or 0),
        "target_roles": list(row.target_roles or []),
        "target_user_ids": list(row.target_user_ids or []),
        "target_group_ids": list(row.target_group_ids or []),
        "target_organization_ids": list(row.target_organization_ids or []),
        "stage": row.stage,
    }


def _strings(raw: Any, field: str) -> list[str] | None:
    if raw in (None, [], ""):
        return None
    if not isinstance(raw, list):
        raise ValidationError(f"{field} must be a list")
    return sorted({str(item).strip()[:64] for item in raw if str(item).strip()}) or None


def _codes(raw: Any, field: str) -> list[str] | None:
    if raw in (None, [], ""):
        return None
    if not isinstance(raw, list):
        raise ValidationError(f"{field} must be a list")
    return sorted({str(item).strip().upper()[:48] for item in raw if str(item).strip()}) or None
