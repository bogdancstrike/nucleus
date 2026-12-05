"""Rules written in the form editor, as graphs and back (§49)."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from src.core.http.errors import ValidationError
from src.core.data.rules import rule_count
from src.models.platform import AlertRule
from src.services.automation.graph.definition.kinds import FLOW
from src.services.automation.graph.definition.shape import _by_id, _outgoing, trigger_of

#: Vertical spacing of a converted rule, matching the canvas's auto-layout.
_ROW = 150


def from_legacy(rule: AlertRule) -> dict[str, Any]:
    """The graph a form-built rule has always meant: schedule → condition → actions."""
    nodes: list[dict[str, Any]] = [
        {
            "id": "trigger",
            "type": "trigger",
            "position": {"x": 0, "y": 0},
            "data": {"event": "SCHEDULE", "resource_type": rule.resource_type,
                     "schedule": rule.schedule or "*/15 * * * *"},
        },
        {
            "id": "condition",
            "type": "condition",
            "position": {"x": 0, "y": _ROW},
            "data": {"tree": rule.condition_tree},
        },
    ]
    edges = [{"id": "e-trigger-condition", "source": "trigger", "port": "out", "target": "condition"}]
    previous = "condition"
    for index, action in enumerate(a for a in (rule.actions or []) if isinstance(a, dict)):
        node_id = f"action{index + 1}"
        nodes.append({"id": node_id, "type": "action",
                      "position": {"x": 0, "y": _ROW * (index + 2)}, "data": dict(action)})
        edges.append({"id": f"e-{previous}-{node_id}", "source": previous, "port": "out", "target": node_id})
        previous = node_id
    return {"nodes": nodes, "edges": edges}


def linear(graph: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any] | None, list[dict[str, Any]]] | None:
    """(trigger, condition, actions) when the graph is one straight line, else None.

    The straight line is what the form editor can show and edit: one trigger,
    at most one condition straight after it, then actions one after another,
    none of them a delay or an approval.
    """
    by_id = _by_id(graph)
    outgoing = _outgoing(graph)
    trigger = trigger_of(graph)
    if trigger is None:
        return None
    incoming: dict[str, int] = {}
    for edge in graph.get("edges") or []:
        incoming[edge["target"]] = incoming.get(edge["target"], 0) + 1
    chain: list[dict[str, Any]] = []
    current = trigger
    seen = {trigger["id"]}
    while True:
        edges = outgoing.get(current["id"], [])
        if not edges:
            break
        if len(edges) != 1:
            return None
        current = by_id[edges[0]["target"]]
        if current["id"] in seen or incoming.get(current["id"], 0) != 1:
            return None
        seen.add(current["id"])
        chain.append(current)
    if len(seen) != len(by_id):
        return None
    condition = None
    if chain and chain[0]["type"] == "condition":
        condition = chain.pop(0)
    for node in chain:
        kind = str((node.get("data") or {}).get("kind") or "").upper()
        if node["type"] != "action" or kind in FLOW:
            return None
    return trigger, condition, chain


def apply_form_edit(graph: dict[str, Any] | None, rule: AlertRule) -> dict[str, Any]:
    """Rebuild a straight-line graph from the rule's (just edited) columns.

    Keeps the trigger as it was — the form editor never changed what starts a
    workflow — and reuses node ids and positions where a node is still there, so
    the canvas does not jump about after somebody edits in the form.
    """
    fresh = from_legacy(rule)
    if graph is None:
        return fresh
    parts = linear(graph)
    if parts is None:
        raise ValidationError(
            "This workflow branches, waits or asks for approval, so the form cannot show all of it. "
            "Edit it on the canvas.",
        )
    trigger, condition, actions = parts
    trigger = deepcopy(trigger)
    trigger["data"]["resource_type"] = rule.resource_type
    if str(trigger["data"].get("event")) == "SCHEDULE":
        trigger["data"]["schedule"] = rule.schedule
    nodes = [trigger]
    edges: list[dict[str, Any]] = []
    previous = trigger
    old = ([condition] if condition else []) + actions
    new = [node for node in fresh["nodes"] if node["type"] != "trigger"]
    if condition is None and not (rule.condition_tree and rule_count(rule.condition_tree)):
        new = [node for node in new if node["type"] != "condition"]
    for index, node in enumerate(new):
        if index < len(old) and old[index]["type"] == node["type"]:
            node = {**node, "id": old[index]["id"], "position": old[index]["position"]}
        nodes.append(node)
        edges.append({"id": f"e-{previous['id']}-{node['id']}", "source": previous["id"],
                      "port": "out", "target": node["id"]})
        previous = node
    return {"nodes": nodes, "edges": edges}
