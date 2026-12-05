"""Condition → action automation (§49): workflows actions rules."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.conftest import persona_claims
from tests.workflows_support import (  # noqa: F401
    RULES,
    _authenticate,
    _condition,
    _mine,
    _rule,
    _run,
    pytestmark,
)


def test_a_role_recipient_is_resolved_when_the_rule_fires(client, monkeypatch):
    """Resolved now and never stored: the point of addressing a role is that
    the answer changes as the team does."""
    headers = _authenticate(monkeypatch)
    rule = _rule(
        client, headers, actions=[{"kind": "NOTIFY", "recipients": {"role": "MANAGER"}}]
    )
    _run(client, headers, rule["id"], dry_run=False)

    from src.models.identity import Role, User

    with session_scope() as session:
        managers = set(
            session.scalars(
                select(User.id).join(Role, User.role_id == Role.id).where(Role.code == "MANAGER")
            ).all()
        )
        reached = {row.user_id for row in session.scalars(_mine(rule["id"])).all()}
    assert managers, "the seed has managers"
    assert reached <= managers


def test_only_the_author_changes_an_automation(client, monkeypatch):
    """It reaches other people's inboxes, so "anybody who may write one may
    rewrite yours" is the wrong default."""
    headers = _authenticate(monkeypatch, "manager", "manager")
    rule = _rule(client, headers)

    # A second person who holds the permission, and is not an administrator.
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims("admin", "manager", sid="auto-other"),
    )
    other = {"Authorization": "Bearer auto-other"}
    assert client.get(f"{RULES}/{rule['id']}", headers=other).status_code == 200
    assert client.put(
        f"{RULES}/{rule['id']}", json={"name": "Mine now"}, headers=other
    ).status_code == 403


def test_an_administrator_can_stop_a_rule_whose_author_has_left(client, monkeypatch):
    headers = _authenticate(monkeypatch, "manager", "manager")
    rule = _rule(client, headers)

    admin = _authenticate(monkeypatch, "admin", "administrator")
    response = client.put(f"{RULES}/{rule['id']}", json={"enabled": False}, headers=admin)
    assert response.status_code == 200
    assert response.get_json()["enabled"] is False


def test_the_run_history_is_kept_and_distinguishes_a_rehearsal(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers, cooldown_minutes=0)
    _run(client, headers, rule["id"], dry_run=True)
    _run(client, headers, rule["id"], dry_run=False)

    history = client.get(f"{RULES}/{rule['id']}/runs", headers=headers).get_json()
    assert history["total"] == 2
    # Newest first, and "we tried it" is not "it happened".
    assert [item["dry_run"] for item in history["items"]] == [False, True]


def test_a_broken_condition_is_reported_as_a_failed_run_not_a_failed_request(
    client, monkeypatch):
    """"This rule has been broken since Tuesday" is what somebody needs to see.

    A field renamed out from under a stored condition cannot fail the request
    that is showing the page — the page asking is the page that has to show
    the reason.
    """
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers)

    from src.models.platform.automation_graphs import AutomationGraph
    from src.models.platform import AlertRule

    with session_scope() as session:
        row = session.get(AlertRule, rule["id"])
        row.condition_tree = _condition("field_that_went_away", ("x",))
        # The graph is the definition the engine runs, so that is where the
        # rename has to land for the run to notice it.
        graph = session.scalar(select(AutomationGraph).where(AutomationGraph.rule_id == row.id))
        published = dict(graph.published)
        published["nodes"] = [
            {**node, "data": {"tree": _condition("field_that_went_away", ("x",))}}
            if node["type"] == "condition" else node
            for node in published["nodes"]
        ]
        graph.published = published

    answer = _run(client, headers, rule["id"], dry_run=True)
    assert answer["error"] and "field_that_went_away" in answer["error"]
    assert answer["matched"] == 0


def test_withdrawing_an_automation_pauses_it_as_well(client, monkeypatch):
    """A soft-deleted rule that is still `enabled` is a rule a scheduler reading
    only `enabled` would keep firing."""
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers)
    assert client.delete(f"{RULES}/{rule['id']}", headers=headers).status_code == 200

    from src.models.platform import AlertRule

    with session_scope() as session:
        row = session.get(AlertRule, rule["id"])
        assert row.deleted_at is not None
        assert row.enabled is False

    assert client.get(f"{RULES}/{rule['id']}", headers=headers).status_code == 404
