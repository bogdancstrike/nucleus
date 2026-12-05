"""A rule's graph: draft, publish, versions, restore and per-node stats."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso, now
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.models.platform.automation_graphs import AutomationGraph, AutomationVersion
from src.models.platform import AlertRule, AlertRuleRun
from src.services.automation.graph.definition.checks import problems
from src.services.automation.graph.definition.legacy import from_legacy
from src.services.automation.graph.definition.shape import PERMISSION, STATS_RUNS, normalize
from src.services.automation.workflows.serializers import _can_edit, _serialize
from src.services.automation.workflows.validation import (
    _require_own as validation_require_own,
)


def ensure(session, rule: AlertRule) -> AutomationGraph:
    """The rule's graph row, created from its form-built columns when missing."""
    row = session.scalar(select(AutomationGraph).where(AutomationGraph.rule_id == rule.id))
    if row is None:
        graph = from_legacy(rule)
        row = AutomationGraph(rule_id=rule.id, draft=graph, published=graph, version=1,
                              published_at=rule.updated_at or now(), published_by_id=rule.owner_id)
        session.add(row)
        session.add(AutomationVersion(rule_id=rule.id, version=1, graph=graph,
                                      note="Converted from the form editor", published_by_id=rule.owner_id))
        session.flush()
    return row


def _rule(session, rule_id: Any) -> AlertRule:
    rule = get_or_404(
        session,
        AlertRule,
        parse_uuid(rule_id, field="rule_id"),
        "That automation does not exist.",
        live=True,
    )
    return rule


def _require_own(rule: AlertRule, principal) -> None:

    validation_require_own(rule, principal)


def detail(session, rule_id: Any, *, principal) -> dict[str, Any]:
    """Everything the canvas opens with."""

    principal.require(PERMISSION)
    rule = _rule(session, rule_id)
    row = ensure(session, rule)
    draft = row.draft or row.published
    versions = session.scalars(
        select(AutomationVersion).where(AutomationVersion.rule_id == rule.id)
        .order_by(AutomationVersion.version.desc()).limit(30)
    ).all()
    return {
        "rule": _serialize(rule, principal, graph=row),
        "draft": draft,
        "published": row.published,
        "version": row.version,
        "published_at": iso(row.published_at),
        "published_by": row.published_by.full_name if row.published_by else None,
        "draft_updated_at": iso(row.draft_updated_at),
        "dirty": (row.draft or None) != (row.published or None) and row.draft is not None,
        "problems": problems(session, normalize(draft)) if draft else [],
        "versions": [
            {"version": item.version, "published_at": iso(item.created_at), "note": item.note,
             "by": item.published_by.full_name if item.published_by else None,
             "nodes": len((item.graph or {}).get("nodes") or [])}
            for item in versions
        ],
        "stats": node_stats(session, rule.id),
        # The token in the path is the trigger's only credential, and a call
        # to it runs as the rule's author: shown to whoever may edit the rule,
        # not to everybody who may read it.
        "webhook_path": (
            f"/public/automations/hooks/{row.webhook_token}"
            if row.webhook_token and _can_edit(rule, principal) else None
        ),
        "can_edit": _can_edit(rule, principal),
    }


def save_draft(session, rule_id: Any, payload: dict[str, Any] | None, *, principal) -> dict[str, Any]:
    """Keep what the canvas holds. `{"graph": null}` throws the draft away."""
    principal.require(PERMISSION)
    rule = _rule(session, rule_id)
    _require_own(rule, principal)
    row = ensure(session, rule)
    body = payload if isinstance(payload, dict) else {}
    if "graph" not in body:
        raise ValidationError("Send the graph to keep, or null to discard the draft.")
    row.draft = normalize(body["graph"]) if body["graph"] is not None else row.published
    row.draft_updated_at = now()
    row.draft_updated_by_id = getattr(principal, "user_id", None)
    session.flush()
    return detail(session, rule.id, principal=principal)


def node_stats(session, rule_id: Any) -> dict[str, Any]:
    """Per-node counts summed over recent real runs — the canvas's history overlay."""
    rows = session.scalars(
        select(AlertRuleRun).where(AlertRuleRun.rule_id == rule_id, AlertRuleRun.dry_run.is_(False))
        .order_by(AlertRuleRun.started_at.desc()).limit(STATS_RUNS)
    ).all()
    nodes: dict[str, dict[str, int]] = {}
    edges: dict[str, int] = {}
    for run in rows:
        detail_ = run.detail if isinstance(run.detail, dict) else {}
        for node_id, counts in (detail_.get("nodes") or {}).items():
            bucket = nodes.setdefault(node_id, {})
            for key, value in (counts or {}).items():
                bucket[key] = bucket.get(key, 0) + int(value or 0)
        for edge_id, value in (detail_.get("edges") or {}).items():
            edges[edge_id] = edges.get(edge_id, 0) + int(value or 0)
    return {"runs": len(rows), "nodes": nodes, "edges": edges}
