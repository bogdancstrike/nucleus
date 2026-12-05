"""Repairing an automation's condition and actions to the current shape."""

from __future__ import annotations

from typing import Any


def _derived_condition(resource) -> dict[str, Any] | None:
    """A condition on a dataset's own state field, or None if it has none.

    Deliberately the same shape the seed builds, so a repaired rule is
    indistinguishable from a freshly seeded one.
    """
    for name in (resource.status_field, "priority", "status"):
        field = resource.fields.by_name.get(name) if name else None
        if field is not None and field.kind == "enum" and field.filterable and field.choices:
            return {
                "type": "group",
                "conjunction": "AND",
                "children1": {
                    "a": {
                        "type": "rule",
                        "properties": {
                            "field": field.name,
                            "operator": "select_any_in",
                            "value": [list(field.choices[:2])],
                        },
                    }
                },
            }
    return None


def _repaired_action(item: dict[str, Any]) -> dict[str, Any] | None:
    """One action in the shape the engine reads, or None if it cannot be.

    `type` → `kind` and an audience word → a recipient declaration: the old
    seed wrote `{"type": "NOTIFY", "audience": "OWNERS"}`, which the engine
    reads as an action addressed to nobody.
    """
    from src.services.automation.workflows import ACTIONS

    kind = str(item.get("kind") or item.get("type") or "").upper()
    action = ACTIONS.get(kind)
    if action is None:
        return None

    repaired: dict[str, Any] = {"kind": kind}
    for name in ("title", "body", "subject", "template", "priority", "assignee_id"):
        if item.get(name):
            repaired[name] = item[name]

    if "recipients" in action.needs:
        existing = item.get("recipients")
        if isinstance(existing, dict) and (
            existing.get("user_ids") or existing.get("role") or existing.get("owner")
        ):
            repaired["recipients"] = existing
        else:
            # `audience: OWNERS` and its friends meant the rule's owner.
            repaired["recipients"] = {"user_ids": [], "role": "", "owner": True}

    if "url" in action.needs:
        url = str(item.get("url") or "")
        if not url.startswith(("http://", "https://")):
            return None
        repaired["url"] = url

    return repaired
