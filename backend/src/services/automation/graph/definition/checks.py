"""What is wrong with a graph before it may be published."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.services.automation.graph.definition.action_config import clean_action
from src.services.automation.graph.definition.kinds import _ports_for
from src.services.automation.graph.definition.shape import _by_id, _outgoing, _resource
from src.services.automation.graph.definition.topology import (
    _check_tree,
    _check_trigger,
    _cycle,
    _reachable,
)


def problems(session, graph: dict[str, Any]) -> list[dict[str, str]]:
    """Everything that stops this graph from being published, per node.

    `node_id` is "" for a problem with the whole graph. Returned rather than
    raised so the canvas can paint every one of them at once.
    """
    found: list[dict[str, str]] = []

    def say(node_id: str, message: str) -> None:
        found.append({"node_id": node_id, "message": message})

    nodes = graph.get("nodes") or []
    triggers = [node for node in nodes if node["type"] == "trigger"]
    if not triggers:
        say("", "A workflow starts with a trigger.")
        return found
    if len(triggers) > 1:
        for node in triggers[1:]:
            say(node["id"], "A workflow has exactly one trigger.")
    trigger = triggers[0]
    by_id = _by_id(graph)
    outgoing = _outgoing(graph)

    resource = _resource((trigger.get("data") or {}).get("resource_type"))
    _check_trigger(session, trigger, resource, outgoing, by_id, say)

    for edge in graph.get("edges") or []:
        source = by_id[edge["source"]]
        if edge["port"] not in _ports_for(source):
            say(source["id"], f"This node has no {edge['port']!r} output.")
        if edge["source"] == edge["target"]:
            say(source["id"], "A node cannot connect to itself.")
        if by_id[edge["target"]]["type"] == "trigger":
            say(source["id"], "Nothing can lead back into the trigger.")

    cycle = _cycle(graph)
    if cycle:
        say(cycle, "This connection makes a loop; a workflow must always move forward.")

    reachable = _reachable(graph, trigger["id"])
    for node in nodes:
        if node["id"] not in reachable:
            say(node["id"], "Not connected to the trigger, so it would never run.")

    actions = 0
    for node in nodes:
        data = node.get("data") or {}
        if node["type"] in ("condition", "branch"):
            _check_tree(data.get("tree"), resource, node["id"], say)
            if node["type"] == "branch" and not outgoing.get(node["id"]):
                say(node["id"], "Connect the Yes or No output — a branch that leads nowhere does nothing.")
        elif node["type"] == "action":
            if node["id"] in reachable:
                actions += 1
            try:
                clean_action(session, data, resource)
            except ValidationError as error:
                say(node["id"], error.message)
    if actions == 0:
        say("", "Add at least one action — a workflow that does nothing cannot be published.")
    return found
