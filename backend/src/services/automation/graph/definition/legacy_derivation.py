"""Deriving the old form-shaped rule from a graph, and describing its trigger."""

from __future__ import annotations

from typing import Any

from src.core.data.rules import describe_tree
from src.services.automation.graph.definition.action_config import clean_action
from src.services.automation.graph.definition.cron import _cron
from src.services.automation.graph.definition.kinds import TRIGGERS
from src.services.automation.graph.definition.shape import _resource, trigger_of
from src.services.automation.workflows.registry import ACTIONS


def derive_legacy(session, graph: dict[str, Any]) -> dict[str, Any]:
    """The `alert_rules` columns a published graph implies, for lists and filters."""

    trigger = trigger_of(graph) or {"data": {}}
    data = trigger.get("data") or {}
    resource = _resource(data.get("resource_type"))
    values: dict[str, Any] = {"resource_type": resource.key if resource else str(data.get("resource_type"))}
    if str(data.get("event")) == "SCHEDULE" and data.get("schedule"):
        values["schedule"] = _cron(str(data["schedule"]))
    first = next(
        (node for node in graph.get("nodes") or [] if node["type"] in ("condition", "branch")), None
    )
    tree = (first.get("data") or {}).get("tree") if first else None
    values["condition_tree"] = tree
    values["condition_text"] = (describe_tree(tree, resource.fields) or None) if (tree and resource) else None
    actions = []
    for node in graph.get("nodes") or []:
        if node["type"] == "action":
            kind = str((node.get("data") or {}).get("kind") or "").upper()
            if kind in ACTIONS:
                actions.append(clean_action(session, node["data"], resource))
    values["actions"] = actions
    return values


def describe_trigger(graph: dict[str, Any] | None) -> dict[str, Any] | None:
    """One line saying what starts a workflow, for the list."""
    trigger = trigger_of(graph)
    if trigger is None:
        return None
    data = trigger.get("data") or {}
    event = str(data.get("event") or "").upper()
    meta = TRIGGERS.get(event, {"label": event})
    text = meta["label"]
    if event == "FIELD_CHANGED" and data.get("field"):
        text = f"{data['field']} changes" + (f" to {data['to']}" if data.get("to") else "")
    elif event == "SCHEDULE":
        text = f"Schedule {data.get('schedule') or ''}".strip()
    elif event == "FORM_SUBMITTED" and data.get("form"):
        text = f"Form {data['form']} submitted"
    return {"event": event, "label": meta["label"], "text": text}
