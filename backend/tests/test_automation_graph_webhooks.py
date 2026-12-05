"""Workflows as node graphs (§49): the canvas's definition, validation and engine: automation graph webhooks."""

from __future__ import annotations

from tests.automation_graph_support import (  # noqa: F401
    PREFIX,
    RULES,
    _auth,
    _create,
    _graph,
    _task,
    pytestmark_db,
)


@pytestmark_db
def test_a_webhook_trigger_runs_for_the_record_it_names(client, monkeypatch):
    headers = _auth(monkeypatch)
    rule = _create(client, headers, _graph("WEBHOOK"))
    detail = client.get(f"{RULES}/{rule['id']}/graph", headers=headers).get_json()
    path = detail["webhook_path"]
    assert path.startswith("/public/automations/hooks/")
    task = _task(client, headers, priority="LOW")
    answer = client.post(f"{PREFIX}{path}", json={"record_id": task["id"]})
    assert answer.status_code == 202 and answer.get_json()["fired"] == 1
    assert client.post(f"{PREFIX}/public/automations/hooks/nope", json={}).status_code == 404
    assert client.post(f"{PREFIX}{path}", json={"record_id": "11111111-1111-1111-1111-111111111111"}).status_code == 404
    client.put(f"{RULES}/{rule['id']}", json={"enabled": False}, headers=headers)
    assert client.post(f"{PREFIX}{path}", json={"record_id": task["id"]}).status_code == 400
    # Publishing again keeps the address.
    client.put(f"{RULES}/{rule['id']}/graph", json={"graph": _graph("WEBHOOK")}, headers=headers)
    again = client.post(f"{RULES}/{rule['id']}/publish", json={}, headers=headers).get_json()
    assert again["webhook_path"] == path


@pytestmark_db
def test_the_webhook_address_is_shown_only_to_who_may_edit_the_rule(client, monkeypatch):
    """The token is the trigger's credential and the call runs as the author."""
    from tests.personas import as_each

    headers = as_each(monkeypatch)
    rule = _create(client, headers("admin"), _graph("WEBHOOK"))
    mine = client.get(f"{RULES}/{rule['id']}/graph", headers=headers("admin")).get_json()
    assert mine["webhook_path"]
    theirs = client.get(f"{RULES}/{rule['id']}/graph", headers=headers("manager")).get_json()
    assert theirs["can_edit"] is False
    assert theirs["webhook_path"] is None
