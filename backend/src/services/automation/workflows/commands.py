"""Writing rules: create, update, remove, run now."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.models.platform import AlertRule
from src.services.automation.graph.lifecycle.editing import (
    after_form_edit,
    check_form_edit,
    create_with_graph,
)
from src.services.automation.graph.definition.shape import normalize, trigger_of
from src.services.automation.graph.lifecycle.storage import ensure
from src.services.automation.workflows.actions import PERMISSION
from src.services.automation.workflows.serializers import _audit_state, _serialize
from src.services.automation.workflows.validation import _require_own, _rule, _validated


def create(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(PERMISSION)

    data = payload if isinstance(payload, dict) else {}
    if data.get("graph") is not None:
        # Written on the canvas: the graph is the definition, and the columns
        # the list reads are projected from it when it is installed.
        graph = normalize(data["graph"])
        trigger = trigger_of(graph) or {"data": {}}
        seed = {
            "name": data.get("name"),
            "description": data.get("description"),
            "resource_type": trigger["data"].get("resource_type") or "task",
            "condition_tree": None,
            "actions": [{"kind": "TASK"}],
        }
        # Paused unless asked otherwise, like a rule from the wizard: a starter
        # graph is installed straight away, and it must not start notifying
        # people about every new record before its author has finished it.
        seed["enabled"] = False
        for key in ("severity", "enabled", "cooldown_minutes"):
            if key in data:
                seed[key] = data[key]
        values = _validated(session, seed, principal=principal, partial=False)
        rule = AlertRule(owner_id=getattr(principal, "user_id", None), **values)
        if "cooldown_minutes" not in data:
            rule.cooldown_minutes = 0
        session.add(rule)
        session.flush()
        graph_row = create_with_graph(session, rule, graph, principal=principal)
    else:
        values = _validated(session, data, principal=principal, partial=False)
        rule = AlertRule(owner_id=getattr(principal, "user_id", None), **values)
        session.add(rule)
        session.flush()
        graph_row = ensure(session, rule)
    audit.record(
        session,
        action="automation.create",
        resource_type="alert_rule",
        resource_id=rule.id,
        resource_label=rule.name,
        principal=principal,
        after=_audit_state(rule),
    )
    return _serialize(rule, principal, graph=graph_row)


def update(session, rule_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    principal.require(PERMISSION)
    rule = _rule(session, rule_id)
    _require_own(rule, principal)
    before = _audit_state(rule)

    values = _validated(session, payload, principal=principal, partial=True)
    structural = {"resource_type", "condition_tree", "actions", "schedule"} & set(values)
    if structural:
        # The form editor changed what the workflow *is*: refused for a graph
        # it cannot represent, carried into a new version otherwise — both
        # editors edit one stored definition.
        check_form_edit(session, rule)
    for name, value in values.items():
        setattr(rule, name, value)
    session.flush()
    if structural:
        after_form_edit(session, rule, principal=principal)
    audit.record(
        session,
        action="automation.update",
        resource_type="alert_rule",
        resource_id=rule.id,
        resource_label=rule.name,
        principal=principal,
        before=before,
        after=_audit_state(rule),
    )
    return _serialize(rule, principal, graph=ensure(session, rule))


def remove(session, rule_id: Any, *, principal) -> dict[str, Any]:
    principal.require(PERMISSION)
    rule = _rule(session, rule_id)
    _require_own(rule, principal)
    rule.deleted_at = now()
    rule.enabled = False
    session.flush()
    audit.record(
        session,
        action="automation.delete",
        resource_type="alert_rule",
        resource_id=rule.id,
        resource_label=rule.name,
        principal=principal,
        before=_audit_state(rule),
    )
    return {"deleted": True, "id": str(rule.id)}
