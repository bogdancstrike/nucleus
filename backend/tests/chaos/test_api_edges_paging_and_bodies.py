"""Edge cases and a security quick-pass on the API (docs/testing/security-edge-cases.md): api edges paging and bodies."""

from __future__ import annotations

import pytest

from tests.chaos.api_edges_support import PREFIX, _deep, _ok_or_client_error, _rule, as_persona  # noqa: F401

pytestmark = pytest.mark.database


@pytest.mark.parametrize("query", ["page_size=0", "page_size=-1", "page_size=201", "page_size=100000",
                                   "page=abc", "page=1e9", "order=sideways"])
@pytest.mark.parametrize("path", ["/admin/audit", "/notifications", "/api/files", "/exports", "/admin/users"])
def test_bad_paging_is_a_400(client, as_persona, path, query):
    response = client.get(f"{PREFIX}{path}?{query}", headers=as_persona("admin"))
    assert response.status_code == 400, response.get_data(as_text=True)[:200]
    assert response.get_json()["error"] == "validation_error"


@pytest.mark.parametrize("query", ["page=-5", "page=999999999999", "sort=nonexistent", "sort=id;drop%20table%20x"])
def test_odd_but_harmless_paging_answers(client, as_persona, query):
    response = client.get(f"{PREFIX}/admin/audit?{query}", headers=as_persona("admin"))
    assert response.status_code == 200


def test_a_page_far_past_the_end_is_empty_not_slow(client, as_persona):
    response = client.post(f"{PREFIX}/api/explorer/query", headers=as_persona("admin"),
                           json={"resource_type": "ticket", "page": 10**15})
    assert response.status_code in (200, 400)
    if response.status_code == 200:
        assert response.get_json()["items"] == []


@pytest.mark.parametrize(("body", "expected"), [
    ({"condition_tree": _deep(11)}, 200),
    ({"condition_tree": _deep(13)}, 400),
    ({"condition_tree": _deep(900)}, 400),
    ({"condition_tree": {"type": "group", "children1": "oops"}}, 400),
    ({"condition_tree": _rule("nope", "equal", [1])}, 400),
    ({"condition_tree": _rule("status", "bogus", [1])}, 400),
    ({"condition_tree": _rule("created_at", "greater", ["not-a-date"])}, 400),
    ({"condition_tree": {"type": "group", "children1": [_rule("status", "equal", ["x"])["children1"][0]] * 500}}, 400),
    ({"filters": {"status": "OPEN' OR 1=1--"}}, 200),
    ({"filters": {"status": {"$ne": 1}}}, 200),
    ({"filters": {"nope": ["x"]}}, 200),
    ({"columns": ["id", "password"]}, 400),
    ({"query_text": "'; DROP TABLE users;--"}, 200),
    ({"query_text": "%_%\\"}, 200),
    ({"query_text": "مرحبا 👩‍💻 ünïcödé 批量"}, 200),
    ({"query_text": "x" * 20000}, 400),
    ({"query_text": "a\u0000b"}, 400),
    ({"page_size": 100000}, 400),
    ({"sort": "nope"}, 200),
])
def test_explorer_refuses_or_survives_abuse(client, as_persona, body, expected):
    response = client.post(f"{PREFIX}/api/explorer/query", headers=as_persona("admin"),
                           json={"resource_type": "ticket", **body})
    assert response.status_code == expected, response.get_data(as_text=True)[:300]
    _ok_or_client_error(response)


def test_numbers_past_range_are_refused_not_a_500(client, as_persona):
    response = client.post(f"{PREFIX}/api/explorer/query", headers=as_persona("admin"),
                           json={"resource_type": "order", "condition_tree": _rule("total", "greater", [10 ** 400])})
    _ok_or_client_error(response)


@pytest.mark.parametrize("raw", ["[1,2,3]", '"just a string"', "not json", "{" * 5000])
def test_non_object_bodies_are_a_400(client, as_persona, raw):
    headers = {**as_persona("admin"), "Content-Type": "application/json"}
    response = client.post(f"{PREFIX}/api/explorer/query", headers=headers, data=raw)
    assert response.status_code == 400


@pytest.mark.parametrize("q", ["%%%", "\u0000", "'; select pg_sleep(5);--", "👩‍💻", "_"])
def test_global_search_takes_anything(client, as_persona, q):
    response = client.get(f"{PREFIX}/api/search/global", query_string={"q": q}, headers=as_persona("user"))
    _ok_or_client_error(response)


@pytest.mark.parametrize(("payload", "status"), [
    ({"name": "big.bin", "size_bytes": 10 ** 12, "mime_type": "application/octet-stream"}, 400),
    ({"name": "x.exe", "size_bytes": 10}, 400),
    ({"name": "", "size_bytes": 10}, 400),
    ({"name": "a.txt", "size_bytes": -1}, 400),
])
def test_upload_tickets_refuse_bad_files(client, as_persona, payload, status):
    response = client.post(f"{PREFIX}/api/files", headers=as_persona("admin"), json=payload)
    assert response.status_code == status, response.get_data(as_text=True)[:200]


@pytest.mark.parametrize("path", ["/api/records/ticket/not-a-uuid", "/api/records/ticket/00000000-0000-0000-0000-000000000000",
                                  "/api/records/nope/00000000-0000-0000-0000-000000000000"])
def test_bad_record_addresses_are_4xx(client, as_persona, path):
    response = client.get(f"{PREFIX}{path}", headers=as_persona("admin"))
    assert 400 <= response.status_code < 500


def test_a_comment_needs_a_record_that_exists(client, as_persona):
    response = client.post(f"{PREFIX}/api/comments", headers=as_persona("admin"), json={
        "resource_type": "ticket", "resource_id": "00000000-0000-0000-0000-000000000000", "body": "orphan"})
    assert response.status_code == 404, response.get_data(as_text=True)[:200]


def test_unicode_round_trips(client, as_persona):
    name = "Edge ✓ مرحبا 👩‍💻 批量 — ünïcödé"
    headers = as_persona("admin")
    made = client.post(f"{PREFIX}/api/kanban/boards", headers=headers, json={"name": name})
    assert made.status_code == 201
    board = made.get_json()
    try:
        assert client.get(f"{PREFIX}/api/kanban/boards/{board['id']}", headers=headers).get_json()["board"]["name"] == name
    finally:
        client.delete(f"{PREFIX}/api/kanban/boards/{board['id']}", headers=headers)
