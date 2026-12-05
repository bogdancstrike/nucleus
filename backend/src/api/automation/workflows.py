"""Automations (§49).

Five endpoints, and the shape says what an automation is. A rule is read and
written like any record. `run` is its own endpoint because evaluating a rule is
not a change to the rule — it is an *event*, it can be a rehearsal, and it
returns what happened rather than the thing it happened to. And `runs` is
separate from the rule because the history outlives the rule's current shape:
somebody reading "why did this go quiet on Tuesday" is reading the run, not
the condition as it stands today.

`catalog` publishes the resources and the action kinds from the same
declarations the engine executes, so the editor cannot offer a rule the engine
would refuse (§76).
"""

from __future__ import annotations

from typing import Any

from src.api.handler import Call, endpoint
from src.core.auth import me, optional_json_object, requires
from src.core.utils.value_cleaners import whole
from src.core.data.db import session_scope
from src.services.automation import workflows as service


@requires("automations.manage")
@endpoint
def rules(call: Call):
    """Every automation, or a new one."""
    principal = me()
    if call.method == "POST":
        with session_scope() as session:
            return (
                service.create(session, call.loose_body, principal=principal),
                201,
            )

    args = call.args
    with session_scope() as session:
        return service.list_rules(session, args, principal=principal), 200


@requires("automations.manage")
@endpoint
def rule(call: Call, rule_id=None):
    """One automation with its recent runs, a change to it, or its withdrawal."""
    principal = me()
    with session_scope() as session:
        if call.method == "PUT":
            return (
                service.update(
                    session, rule_id, call.loose_body, principal=principal
                ),
                200,
            )
        if call.method == "DELETE":
            return service.remove(session, rule_id, principal=principal), 200
        return service.get(session, rule_id, principal=principal), 200


@requires("automations.manage")
def run(app=None, operation: str = "", request=None, rule_id=None, **_: Any):
    """Evaluate now — a dry run by default, because that is the safe reading."""
    principal = me()
    with session_scope() as session:
        return (
            service.run_now(
                session, rule_id, optional_json_object(),
                principal=principal,
            ),
            200,
        )


@requires("automations.manage")
@endpoint
def runs(call: Call, rule_id=None):
    """What this automation has done, most recent first."""
    principal = me()
    limit = whole("limit must be a whole number.", details={"field": "limit"})(call.args.get("limit", 25))
    with session_scope() as session:
        return (
            service.runs(session, rule_id, principal=principal, limit=limit),
            200,
        )


@requires("automations.manage")
@endpoint
def catalog(call: Call):
    """What an automation may watch and what it may do."""
    principal = me()
    with session_scope() as session:
        return service.catalogue(session, principal=principal), 200


# ── The canvas (§49): a workflow as a node graph ─────────────────────────


@requires("automations.manage")
@endpoint
def scheduler(call: Call):
    """Run scheduled workflows that are due, and resume delays that are over."""
    from src.services.automation import graph as automation_graph

    principal = me()
    with session_scope() as session:
        return automation_graph.run_scheduler(session, principal=principal), 200


def hook(app=None, operation: str = "", request=None, token=None, **_: Any):
    """A webhook trigger. The token in the address is the credential."""
    from src.services.automation import graph as automation_graph

    with session_scope() as session:
        return (
            automation_graph.fire_webhook(
                session, token, optional_json_object()
            ),
            202,
        )
