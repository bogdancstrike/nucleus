"""Publishing an automation graph: installing the draft as the live rule."""

from __future__ import annotations

import secrets
from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.models.platform.automation_graphs import AutomationGraph, AutomationVersion
from src.models.platform import AlertRule
from src.services.automation.graph.definition.checks import problems
from src.services.automation.graph.definition.legacy_derivation import derive_legacy
from src.services.automation.graph.definition.shape import PERMISSION, _resource, normalize, trigger_of
from src.services.automation.graph.execution.walk import resource_for_principal
from src.services.automation.workflows.serializers import _audit_state
from src.services.automation.graph.lifecycle.storage import _require_own, _rule, detail, ensure


def publish(session, rule_id: Any, payload: dict[str, Any] | None, *, principal) -> dict[str, Any]:
    """Make the draft the version that runs — refused, per node, if it cannot run."""

    principal.require(PERMISSION)
    rule = _rule(session, rule_id)
    _require_own(rule, principal)
    row = ensure(session, rule)
    graph = normalize(row.draft or row.published)
    found = problems(session, graph)
    if found:
        raise ValidationError(
            f"{len(found)} thing{'s' if len(found) != 1 else ''} to fix before this can be published.",
            details={"problems": found},
        )
    resource = _resource(trigger_of(graph)["data"].get("resource_type"))
    resource_for_principal(resource, principal)
    before = _audit_state(rule)
    _install(session, rule, row, graph, principal=principal,
             note=str((payload or {}).get("note") or "").strip()[:500] or None)
    audit.record(
        session, action="automation.publish", resource_type="alert_rule", resource_id=rule.id,
        resource_label=rule.name, principal=principal, before=before,
        after={**_audit_state(rule), "version": row.version},
        message=f"published version {row.version}",
    )
    return detail(session, rule.id, principal=principal)


def _install(session, rule: AlertRule, row: AutomationGraph, graph: dict[str, Any], *, principal,
             note: str | None) -> None:
    """Make `graph` the published version, and project it onto the rule."""
    for name, value in derive_legacy(session, graph).items():
        setattr(rule, name, value)
    trigger = trigger_of(graph)
    if trigger and trigger["data"].get("event") == "WEBHOOK" and not row.webhook_token:
        row.webhook_token = secrets.token_urlsafe(24)
    row.draft = graph
    row.published = graph
    row.version = int(row.version or 0) + 1
    row.published_at = now()
    row.published_by_id = getattr(principal, "user_id", None)
    session.add(AutomationVersion(rule_id=rule.id, version=row.version, graph=graph, note=note,
                                  published_by_id=row.published_by_id))
    session.flush()
