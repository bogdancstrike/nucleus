"""Condition → action automation (§49): workflows dry run cooldowns."""

from __future__ import annotations

from tests.workflows_support import (  # noqa: F401
    RULES,
    _authenticate,
    _rule,
    _run,
    pytestmark,
)


def test_the_rule_says_which_records_it_is_holding_back_and_until_when(
    client, monkeypatch
):
    """The answer to "why has it gone quiet", derived rather than stored."""
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers, cooldown_minutes=120)
    _run(client, headers, rule["id"], dry_run=False)

    detail = client.get(f"{RULES}/{rule['id']}", headers=headers).get_json()
    assert detail["cooling_down"], "it just fired on several records"
    entry = detail["cooling_down"][0]
    assert entry["record"] and entry["until"] > entry["last_fired_at"]


def test_shortening_the_cooldown_takes_effect_immediately(client, monkeypatch):
    """Which is why the expiry is derived at read time and never stored."""
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers, cooldown_minutes=600)
    _run(client, headers, rule["id"], dry_run=False)
    assert client.get(f"{RULES}/{rule['id']}", headers=headers).get_json()["cooling_down"]

    client.put(f"{RULES}/{rule['id']}", json={"cooldown_minutes": 0}, headers=headers)
    detail = client.get(f"{RULES}/{rule['id']}", headers=headers).get_json()
    assert detail["cooling_down"] == []
