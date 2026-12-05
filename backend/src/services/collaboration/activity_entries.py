"""One activity row as the feed shows it, and the kind vocabulary."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.core.utils.naming import initials


#: The kinds the feed groups by, in the order the strip offers them.
#:
#: Written down here rather than read off the rows, because a vocabulary
#: derived from the data disappears one item at a time as a quiet installation
#: stops producing that kind — and "no security events today" is a fact worth
#: showing, not a chip worth hiding. Kept in step with
#: `core/audit._activity_kind`, which is what writes them.
KINDS: tuple[tuple[str, str], ...] = (
    ("RECORD", "Records"),
    ("UPDATE", "Edits"),
    ("STATUS", "Status changes"),
    ("COMMENT", "Comments"),
    ("FILE", "Files"),
    ("ASSIGNMENT", "Assignments"),
    ("SECURITY", "Sign-ins"),
    ("SYSTEM", "System"),
)


KIND_LABELS = dict(KINDS)


def _entry(row) -> dict[str, Any]:
    """One row, as the feed reads it.

    `resource_path` rather than a URL assembled in the browser: which page a
    resource opens on is declared once, beside the resource, and a feed that
    built its own links would be a second router.
    """
    return {
        "id": str(row.id),
        "occurred_at": _iso(row.occurred_at),
        "kind": row.kind,
        "kind_label": KIND_LABELS.get(row.kind, row.kind),
        "action": row.action,
        # The initials come from the one rule (`core/utils/naming`), not from a
        # split done in the browser: two copies of "what are somebody's
        # initials" is how the same person ends up with two avatars.
        "actor": {
            "id": str(row.actor_id) if row.actor_id else None,
            "name": row.actor_label,
            "initials": initials(row.actor_label) if row.actor_label else None,
        },
        "resource_type": row.resource_type,
        "resource_id": row.resource_id,
        "resource_label": row.resource_label,
        "resource_path": _path_for(row.resource_type, row.resource_id),
        "summary": row.summary,
        "changed": list((row.metadata_json or {}).get("changed") or []),
    }


def _path_for(resource_type: str | None, resource_id: str | None) -> str | None:
    """Where this entry's subject lives, from the resource declarations."""
    if not resource_type or not resource_id:
        return None
    from src.services.records.explorer import resources

    resource = resources().get(resource_type)
    return f"{resource.path}/{resource_id}" if resource and resource.path else None


def _iso(value) -> str | None:
    return value.isoformat().replace("+00:00", "Z") if value else None


def _kind(raw: Any) -> str:
    kind = str(raw or "").strip().upper()
    if not kind:
        return ""
    if kind not in KIND_LABELS:
        raise ValidationError(
            "That is not an activity kind.",
            details={"kind": kind, "allowed": [key for key, _ in KINDS]},
        )
    return kind
