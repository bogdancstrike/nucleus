"""Request bodies are read strictly: an object is not a title, and "false" is not true (AUDIT c6f419e).

`str(body.get("name") or "")` stored `{"a": 1}` as the text `{'a': 1}`, and
`bool(body.get("pinned"))` read the string "false" as on. Writes now go
through `string_of` / `flag_of` (and the schema cleaners `text` / `flag`),
which answer 400 naming the field instead.
"""

from __future__ import annotations

import pytest

from src.core.utils.cleaners import text
from src.core.http.errors import ValidationError
from src.core.utils.validation import Field, Schema
from src.core.utils.value_cleaners import flag
from tests.mail_support import THREADS, _compose
from tests.personas import PREFIX, as_each

SWITCHES = Schema([Field("title", text(80)), Field("pinned", flag)])


@pytest.mark.parametrize("sent", [{"a": 1}, ["a"], True])
def test_a_schema_text_field_refuses_what_is_not_text_and_names_the_field(sent):
    with pytest.raises(ValidationError, match="title must be text") as refused:
        SWITCHES.validate({"title": sent})
    assert refused.value.details == {"field": "title"}


def test_a_number_still_reads_as_text_and_null_as_empty():
    assert SWITCHES.validate({"title": 42})["title"] == "42"
    assert SWITCHES.validate({"title": None})["title"] == ""


@pytest.mark.parametrize("sent", ["false", "true", 0, 1, []])
def test_a_schema_switch_is_a_json_boolean_and_names_the_field(sent):
    with pytest.raises(ValidationError, match="pinned must be true or false"):
        SWITCHES.validate({"pinned": sent})


def test_a_schema_switch_reads_null_as_off():
    assert SWITCHES.validate({"pinned": None})["pinned"] is False
    assert SWITCHES.validate({"pinned": True})["pinned"] is True


@pytest.mark.database
def test_a_group_colour_sent_as_an_object_is_refused_not_stored_as_its_repr(client, monkeypatch):
    admin = as_each(monkeypatch)("admin")
    answer = client.post(f"{PREFIX}/admin/groups", headers=admin,
                         json={"name": "Strict colour", "color": {"a": 1}})
    assert answer.status_code == 400, answer.get_json()
    assert answer.get_json()["details"] == {"field": "color"}


@pytest.mark.database
def test_a_thread_starred_with_the_string_false_is_refused_rather_than_starred(client, monkeypatch):
    admin = as_each(monkeypatch)("admin")
    thread = _compose(client, admin)
    answer = client.put(f"{THREADS}/{thread['id']}", json={"is_starred": "false"}, headers=admin)
    assert answer.status_code == 400, answer.get_json()
    assert answer.get_json()["details"] == {"field": "is_starred"}
    unchanged = client.put(f"{THREADS}/{thread['id']}", json={"is_starred": False}, headers=admin)
    assert unchanged.status_code == 200 and unchanged.get_json()["is_starred"] is False
