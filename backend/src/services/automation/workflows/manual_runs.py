"""Running a workflow now, by hand, and the dry evaluation it shares with the scheduler."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.http.errors import ValidationError
from src.models.platform import AlertRule
from src.services.automation.graph.execution.runs import evaluate as runs_evaluate
from src.services.automation.workflows.actions import PERMISSION
from src.services.automation.workflows.validation import _require_own, _rule


def evaluate(session, rule: AlertRule, *, principal, dry_run: bool) -> dict[str, Any]:
    """Run one rule: select what matches, act on what is not cooling down.

    The graph engine (`automation_graph.evaluate`) is the one evaluator: a
    form-built rule is a straight-line graph, so "run now" on it walks exactly
    the code a canvas-built workflow walks. Returns the run as the page reads
    it; the run row is written whichever way the evaluation went.
    """

    return runs_evaluate(session, rule, principal=principal, dry_run=dry_run)


def run_now(session, rule_id: Any, payload: dict[str, Any] | None, *, principal) -> dict[str, Any]:
    """Evaluate a rule on demand — as a dry run, or for real.

    A disabled rule may still be dry-run: reading what it *would* do is how
    somebody decides whether to enable it, and refusing that is refusing the
    only safe way to find out. Firing a disabled rule is refused, because
    "paused" has to mean something.
    """
    principal.require(PERMISSION)
    rule = _rule(session, rule_id)
    dry_run = bool((payload or {}).get("dry_run", True))
    if not dry_run:
        _require_own(rule, principal)
        if not rule.enabled:
            raise ValidationError(
                "That automation is paused. Dry-run it, or enable it first.",
                details={"rule_id": str(rule.id)},
            )
    answer = evaluate(session, rule, principal=principal, dry_run=dry_run)
    if not dry_run:
        audit.record(
            session,
            action="automation.run",
            resource_type="alert_rule",
            resource_id=rule.id,
            resource_label=rule.name,
            principal=principal,
            metadata={"matched": answer["matched"], "fired": answer["fired"]},
            message=f"{answer['fired']} of {answer['matched']} matches acted on",
            # Audited, but not in the human feed (§35). An automation firing is
            # the platform doing its job, not a person doing something — and a
            # feed of "3 of 11 matches acted on" every quarter of an hour
            # drowns everything a colleague actually did. The run history on
            # the rule is where this belongs, and it is already there.
            activity=False,
        )
    return answer
