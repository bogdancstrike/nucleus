"""Workflows as node graphs (§49): shape, validation, the walking engine, storage, triggers and waits.
See docs/architecture/backend/automation-graph.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "definition.kinds": (
        "MAX_WAIT_MINUTES", "TRIGGERS", "FLOW", "PORTS", "_ports_for", "APPROVAL_KIND",
        "catalogue_extras",
    ),
    "definition.shape": (
        "PERMISSION", "MAX_NODES", "MAX_EDGES", "STATS_RUNS", "_NODE_ID", "_ACTIVE", "normalize",
        "_number", "trigger_of", "_by_id", "_outgoing", "_resource", "assignable_field",
    ),
    "definition.cron": ("_cron", "_CRON_RANGES", "_cron_values", "_cron_int", "cron_matches", "cron_due"),
    "definition.action_config": ("clean_action", "_clean_flow", "_clean_update", "_clean_create"),
    "definition.checks": ("problems",),
    "definition.topology": ("_check_trigger", "_check_tree", "_reachable", "_cycle"),
    "definition.legacy": ("_ROW", "from_legacy", "linear", "apply_form_edit"),
    "definition.legacy_derivation": ("derive_legacy", "describe_trigger"),
    "execution.walk": ("Walk", "_matches_for", "_filter", "resource_for_principal"),
    "execution.flow": ("_flow", "_ask"),
    "execution.engine": ("_walk", "_run_action"),
    "execution.runs": ("evaluate",),
    "execution.preview": ("trace", "samples"),
    "lifecycle.storage": ("ensure", "_rule", "_require_own", "detail", "save_draft", "node_stats"),
    "lifecycle.publishing": ("publish", "_install"),
    "lifecycle.editing": ("restore", "create_with_graph", "after_form_edit", "check_form_edit"),
    "execution.triggers": ("on_record_write", "_event_matches", "fire_webhook"),
    "execution.waits": ("resume", "_resume_on_decision", "pending_waits"),
    "execution.scheduler": ("run_due", "run_scheduler", "_LAST_CATCH_UP", "CATCH_UP_SECONDS", "catch_up"),
})
