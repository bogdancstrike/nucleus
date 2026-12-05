"""The automation graph editor's endpoints: draft graph, publish, restore, test run and sample records (§54)."""

from __future__ import annotations

from typing import Any

from src.api.handler import Call, endpoint
from src.core.auth import me, optional_json_object, requires
from src.core.data.db import session_scope


@requires("automations.manage")
@endpoint
def graph(call: Call, rule_id=None):
    """The canvas's draft, the published version, versions and run counts — or a saved draft."""
    from src.services.automation import graph as automation_graph

    principal = me()
    with session_scope() as session:
        if call.method == "PUT":
            return (
                automation_graph.save_draft(
                    session, rule_id, call.loose_body, principal=principal
                ),
                200,
            )
        return automation_graph.detail(session, rule_id, principal=principal), 200


@requires("automations.manage")
def publish(app=None, operation: str = "", request=None, rule_id=None, **_: Any):
    """Make the draft the version that runs; refused per node if it cannot run."""
    from src.services.automation import graph as automation_graph

    principal = me()
    with session_scope() as session:
        return (
            automation_graph.publish(
                session, rule_id, optional_json_object(),
                principal=principal,
            ),
            200,
        )


@requires("automations.manage")
def restore(app=None, operation: str = "", request=None, rule_id=None, **_: Any):
    """Copy an earlier published version into the draft."""
    from src.services.automation import graph as automation_graph

    principal = me()
    with session_scope() as session:
        return (
            automation_graph.restore(
                session, rule_id, optional_json_object(),
                principal=principal,
            ),
            200,
        )


@requires("automations.manage")
def test(app=None, operation: str = "", request=None, rule_id=None, **_: Any):
    """Walk one sample record through the draft, writing nothing."""
    from src.services.automation import graph as automation_graph

    principal = me()
    with session_scope() as session:
        return (
            automation_graph.trace(
                session, rule_id, optional_json_object(),
                principal=principal,
            ),
            200,
        )


@requires("automations.manage")
@endpoint
def samples(call: Call, rule_id=None):
    """Records to test with, from the trigger's dataset."""
    from src.services.automation import graph as automation_graph

    principal = me()
    args = call.args
    with session_scope() as session:
        return automation_graph.samples(session, rule_id, args, principal=principal), 200
