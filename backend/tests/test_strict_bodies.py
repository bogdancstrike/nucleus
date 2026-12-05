"""Malformed JSON, a body that is not an object, and wrong types are 400s.

Handlers that read the body "loosely" used to treat `{"a": ` as no body at
all and answer 200; kanban turned any value into text with `str()`.
"""

from __future__ import annotations

import uuid

import pytest

from tests.personas import PREFIX, sign_in

pytestmark = pytest.mark.database

_LOOSE_WRITES = [
    ("POST", "/api/kanban/boards"),
    ("POST", "/api/calendar/events"),
    ("POST", "/api/announcements"),
    ("POST", "/api/automations/rules"),
    ("POST", "/admin/groups"),
    ("PUT", "/admin/organizations/00000000-0000-0000-0000-000000000000"),
    ("POST", "/api/mail/messages"),
    ("POST", "/api/mail/threads/bulk"),
    ("PUT", "/admin/integrations/00000000-0000-0000-0000-000000000000"),
    ("POST", "/api/onboarding/dismiss"),
]


@pytest.mark.parametrize(("method", "path"), _LOOSE_WRITES)
@pytest.mark.parametrize("raw", ['{"a": ', "[1, 2]", '"text"'])
def test_a_malformed_or_non_object_body_is_a_400(client, monkeypatch, method, path, raw):
    headers = {**sign_in(monkeypatch, "admin"), "Content-Type": "application/json"}
    answer = client.open(f"{PREFIX}{path}", method=method, headers=headers, data=raw)
    assert answer.status_code == 400, (path, raw, answer.status_code, answer.get_data(as_text=True)[:200])
    assert answer.get_json()["error"] == "validation_error"


def test_a_form_encoded_body_is_not_read_as_no_body(client, monkeypatch):
    headers = sign_in(monkeypatch, "admin")
    answer = client.put(f"{PREFIX}/api/me", headers=headers, data={"display_name": "x"})
    assert answer.status_code == 400


@pytest.mark.parametrize("name", [123, True, {"a": 1}, [1], "x" * 161])
def test_kanban_refuses_a_board_name_that_is_not_short_text(client, monkeypatch, name):
    headers = sign_in(monkeypatch, "admin")
    answer = client.post(f"{PREFIX}/api/kanban/boards", headers=headers, json={"name": name})
    assert answer.status_code == 400, answer.get_json()
    assert answer.get_json()["details"]["field"] == "name"


def test_kanban_lanes_and_cards_check_their_types_too(client, monkeypatch):
    headers = sign_in(monkeypatch, "admin")
    made = client.post(
        f"{PREFIX}/api/kanban/boards", headers=headers, json={"name": f"Strict {uuid.uuid4().hex[:6]}"}
    )
    assert made.status_code == 201, made.get_json()
    board = made.get_json()
    board_id = board.get("id") or board["board"]["id"]
    try:
        bad_lane = client.post(f"{PREFIX}/api/kanban/boards/{board_id}/lanes", headers=headers,
                               json={"name": "Lane", "is_done": "yes"})
        assert bad_lane.status_code == 400 and bad_lane.get_json()["details"]["field"] == "is_done"
        for body in ({"title": ["x"]}, {"title": "Card", "story_points": "lots"},
                     {"title": "Card", "story_points": -1}, {"title": "Card", "story_points": True}):
            answer = client.post(f"{PREFIX}/api/kanban/boards/{board_id}/cards", headers=headers, json=body)
            assert answer.status_code == 400, (body, answer.get_json())
        good = client.post(f"{PREFIX}/api/kanban/boards/{board_id}/cards", headers=headers,
                           json={"title": "Card", "story_points": "2.5"})
        assert good.status_code == 201, good.get_json()
        archived = client.put(f"{PREFIX}/api/kanban/boards/{board_id}", headers=headers,
                              json={"is_archived": "false"})
        assert archived.status_code == 400
    finally:
        client.delete(f"{PREFIX}/api/kanban/boards/{board_id}", headers=headers)


def test_the_inputs_helpers_directly():
    from decimal import Decimal

    from src.core.http.errors import ValidationError
    from src.services.work.kanban import inputs

    assert inputs.text({}, "name", limit=5) == ""
    assert inputs.text({"name": " ab "}, "name", limit=5) == "ab"
    assert inputs.flag({}, "f") is False and inputs.flag({"f": True}, "f") is True
    assert inputs.points(None) is None and inputs.points("") is None
    assert inputs.points(3) == Decimal("3.0")
    for bad in ({"x": 1}, "NaN", 10000):
        with pytest.raises(ValidationError):
            inputs.points(bad)
