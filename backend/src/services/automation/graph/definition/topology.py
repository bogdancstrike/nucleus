"""Graph shape checks: the trigger, the tree, reachability and cycles."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.http.errors import ValidationError
from src.core.data.rules import compile_tree, rule_count
from src.services.automation.graph.definition.cron import _cron
from src.services.automation.graph.definition.kinds import TRIGGERS
from src.services.automation.graph.definition.shape import _by_id, _outgoing


def _check_trigger(session, trigger, resource, outgoing, by_id, say) -> None:
    data = trigger.get("data") or {}
    event = str(data.get("event") or "").upper()
    if event not in TRIGGERS:
        say(trigger["id"], "Choose what starts this workflow.")
    if resource is None:
        say(trigger["id"], "Choose the dataset this workflow watches.")
        return
    if not outgoing.get(trigger["id"]):
        say(trigger["id"], "Connect the trigger to the first step.")
    if event == "FIELD_CHANGED" and str(data.get("field") or "") not in resource.fields.by_name:
        say(trigger["id"], "Choose which field's change starts this workflow.")
    if event == "SCHEDULE":
        try:
            _cron(str(data.get("schedule") or ""))
        except ValidationError as error:
            say(trigger["id"], error.message)
        first = [by_id[edge["target"]] for edge in outgoing.get(trigger["id"], [])]
        if len(first) != 1 or first[0]["type"] != "condition":
            say(trigger["id"], "A scheduled workflow starts with one condition: it says which records each run looks at.")
    if event == "FORM_SUBMITTED" and data.get("form"):
        from src.models.decisions.forms import IntakeForm

        if session.scalar(select(IntakeForm.id).where(IntakeForm.slug == str(data["form"]))) is None:
            say(trigger["id"], "That form does not exist.")


def _check_tree(tree: Any, resource, node_id: str, say) -> None:
    if not isinstance(tree, dict) or rule_count(tree) == 0:
        say(node_id, "Add at least one rule to this condition.")
        return
    if resource is None:
        return
    try:
        if compile_tree(tree, resource.fields) is None:
            say(node_id, "Finish the rules in this condition — each needs a value.")
    except ValidationError as error:
        say(node_id, error.message)


def _reachable(graph: dict[str, Any], start: str) -> set[str]:
    outgoing = _outgoing(graph)
    seen = {start}
    stack = [start]
    while stack:
        for edge in outgoing.get(stack.pop(), []):
            if edge["target"] not in seen:
                seen.add(edge["target"])
                stack.append(edge["target"])
    return seen


def _cycle(graph: dict[str, Any]) -> str | None:
    """The id of a node on a loop, or None. Iterative three-colour DFS."""
    outgoing = _outgoing(graph)
    state: dict[str, int] = {}
    for root in _by_id(graph):
        if state.get(root):
            continue
        stack: list[tuple[str, int]] = [(root, 0)]
        state[root] = 1
        while stack:
            node, index = stack[-1]
            edges = outgoing.get(node, [])
            if index < len(edges):
                stack[-1] = (node, index + 1)
                target = edges[index]["target"]
                if state.get(target) == 1:
                    return node
                if not state.get(target):
                    state[target] = 1
                    stack.append((target, 0))
            else:
                state[node] = 2
                stack.pop()
    return None
