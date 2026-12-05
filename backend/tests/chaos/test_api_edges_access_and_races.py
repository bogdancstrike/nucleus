"""Edge cases and a security quick-pass on the API (docs/testing/security-edge-cases.md): api edges access and races."""

from __future__ import annotations

import threading

import pytest

from tests.chaos.api_edges_support import PREFIX, as_persona, task  # noqa: F401

pytestmark = pytest.mark.database


def test_private_things_stay_private_across_personas(client, as_persona):
    admin = as_persona("admin")
    board = client.post(f"{PREFIX}/api/kanban/boards", headers=admin, json={"name": "Edge private board"}).get_json()
    dashboard = client.post(f"{PREFIX}/api/dashboards", headers=admin, json={"name": "Edge private dashboard"})
    assert dashboard.status_code in (200, 201), dashboard.get_data(as_text=True)[:200]
    dashboard = dashboard.get_json()
    try:
        user = as_persona("user")
        for method, path, body in [
            ("GET", f"/api/kanban/boards/{board['id']}", None),
            ("PUT", f"/api/kanban/boards/{board['id']}", {"name": "pwned"}),
            ("DELETE", f"/api/kanban/boards/{board['id']}", None),
            ("GET", f"/api/dashboards/{dashboard['id']}", None),
            ("PUT", f"/api/dashboards/{dashboard['id']}", {"name": "pwned"}),
            ("DELETE", f"/api/dashboards/{dashboard['id']}", None),
        ]:
            response = client.open(f"{PREFIX}{path}", method=method, headers=user, json=body)
            assert response.status_code in (403, 404), (method, path, response.status_code)
        admin = as_persona("admin")
        assert client.get(f"{PREFIX}/api/kanban/boards/{board['id']}", headers=admin).get_json()["board"]["name"] \
            == "Edge private board"
    finally:
        admin = as_persona("admin")
        client.delete(f"{PREFIX}/api/kanban/boards/{board['id']}", headers=admin)
        client.delete(f"{PREFIX}/api/dashboards/{dashboard['id']}", headers=admin)


@pytest.mark.parametrize(("method", "path", "body"), [
    ("GET", "/admin/audit", None), ("GET", "/admin/logs", None), ("POST", "/admin/roles", {"code": "X", "name": "x"}),
    ("PUT", "/admin/settings/retention.log_days", {"value": 1}), ("POST", "/admin/logs/prune", {}),
])
def test_admin_surfaces_refuse_a_viewer(client, as_persona, method, path, body):
    response = client.open(f"{PREFIX}{path}", method=method, headers=as_persona("user"), json=body)
    assert response.status_code == 403


def test_impersonation_header_is_ignored_for_a_non_admin(client, as_persona):
    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        admin_id = str(session.query(User.id).filter(User.username == "admin").scalar())
    headers = {**as_persona("user"), "X-Impersonate-User": admin_id}
    me = client.get(f"{PREFIX}/api/me", headers=headers).get_json()
    assert "admin" not in str(me.get("username") or me.get("user", {}).get("username") or "")


def test_a_second_save_of_the_same_version_is_a_409(client, as_persona, task):
    headers = as_persona("admin")
    seen = task.get("updated_at") or task.get("record", {}).get("updated_at")
    url = f"{PREFIX}/api/records/task/{task['id']}"
    first = client.put(url, headers=headers, json={"title": "first", "expected_updated_at": seen})
    assert first.status_code == 200
    second = client.put(url, headers=headers, json={"title": "second", "expected_updated_at": seen})
    assert second.status_code == 409, "the second editor overwrote the first"
    assert second.get_json()["error"] == "conflict"


def test_simultaneous_saves_of_one_version_let_exactly_one_through(app, as_persona, task):
    headers = as_persona("admin")
    seen = task.get("updated_at") or task.get("record", {}).get("updated_at")
    url = f"{PREFIX}/api/records/task/{task['id']}"
    statuses: list[int] = []
    gate = threading.Barrier(4)

    def save(n: int):
        local = app.test_client()
        gate.wait()
        statuses.append(local.put(url, headers=headers, json={"title": f"racer {n}", "expected_updated_at": seen}).status_code)

    threads = [threading.Thread(target=save, args=(n,)) for n in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(30)
    assert sorted(statuses) == [200, 409, 409, 409], statuses
