"""Condition → action automation (§49): workflows access cron."""

from __future__ import annotations

from tests.workflows_support import (  # noqa: F401
    RULES,
    _authenticate,
    _condition,
    _rule,
    _run,
    pytestmark,
)


def test_a_schedule_is_five_cron_fields(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.post(
        RULES,
        json={"name": "Runs on Tuesdays sometime", "resource_type": "task",
              "condition_tree": _condition(), "actions": [{"kind": "TASK"}],
              "schedule": "every fifteen minutes"},
        headers=headers,
    )
    assert response.status_code == 400
    assert "five cron fields" in response.get_json()["message"]


def test_the_stored_text_is_rendered_by_the_same_module_that_compiles_it(
    client, monkeypatch
):
    """The whole point of an inspector is that it cannot drift (§51)."""
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers, condition_tree=_condition("status", ("NEW", "BLOCKED")))

    from src.core.data.rules import describe_tree
    from src.services.records.explorer import resources

    expected = describe_tree(rule["condition_tree"], resources()["task"].fields)
    assert rule["condition_text"] == expected
    assert "Status" in rule["condition_text"]


def test_a_rule_with_no_condition_matches_nothing(client, monkeypatch):
    """Reading "no conditions" as "everything" is the reading that sends the
    forty messages."""
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers, condition_tree=None)
    assert _run(client, headers, rule["id"])["matched"] == 0
