"""One set of rules turns a form value: record coercion kinds."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import Column, Float, Integer, Numeric, String

from src.core.http.errors import ConflictError, ValidationError
from src.services.records import writes as rw
from tests.record_coercion_support import _field, _spec  # noqa: F401


def test_blank_means_empty_for_every_kind():
    for raw in (None, "", "   "):
        assert rw._value(None, _field("number"), _spec(), raw) is None


def test_an_enum_is_upper_cased_and_checked_against_its_choices():
    status = _field("enum", title="Status", choices=("OPEN", "DONE"))
    assert rw._value(None, status, _spec(), " open ") == "OPEN"
    with pytest.raises(ValidationError, match="not a status"):
        rw._value(None, status, _spec(), "lost")
    assert rw._value(None, _field("enum"), _spec(), "anything") == "ANYTHING"  # no declared choices


@pytest.mark.parametrize(("raw", "expected"), [
    (True, True), (False, False), ("yes", True), ("1", True), ("TRUE", True), ("no", False), ("0", False),
])
def test_a_flag_accepts_the_usual_spellings(raw, expected):
    assert rw._value(None, _field("bool"), _spec(), raw) is expected


def test_a_flag_refuses_anything_else():
    with pytest.raises(ValidationError, match="true or false"):
        rw._value(None, _field("bool", title="Billable"), _spec(), "maybe")


def test_a_number_takes_its_columns_type_and_its_range():
    whole = _field("number", title="Points", column=Column("p", Integer))
    money = _field("number", title="Amount", column=Column("a", Numeric(12, 2)))
    ratio = _field("number", title="Ratio", column=Column("r", Float))
    assert rw._value(None, whole, _spec(), "7.6") == 8
    assert rw._value(None, money, _spec(), "12.50") == Decimal("12.50")
    assert rw._value(None, ratio, _spec(), 0.25) == 0.25
    with pytest.raises(ValidationError, match="must be a number"):
        rw._value(None, whole, _spec(), "seven")
    with pytest.raises(ValidationError, match="between 0 and 100"):
        rw._value(None, whole, _spec(0, 100), 101)
    with pytest.raises(ValidationError, match="at least 1"):
        rw._value(None, whole, _spec(minimum=1), 0)
    with pytest.raises(ValidationError, match="at most 5"):
        rw._value(None, whole, _spec(maximum=5), 6)


def test_a_moment_is_an_aware_utc_instant():
    due = _field("datetime", title="Due")
    assert rw._value(None, due, _spec(), "2027-03-14") == datetime(2027, 3, 14, tzinfo=UTC)
    assert rw._value(None, due, _spec(), "2027-03-14T09:30:00Z") == datetime(2027, 3, 14, 9, 30, tzinfo=UTC)
    assert rw._value(None, due, _spec(), "2027-03-14T09:30:00") == datetime(2027, 3, 14, 9, 30, tzinfo=UTC)
    with pytest.raises(ValidationError, match="date or timestamp"):
        rw._value(None, due, _spec(), "the fourteenth")


def test_a_checklist_is_a_bounded_list_of_items_with_text():
    checklist = _field("json", title="Checklist")
    assert rw._value(None, checklist, _spec(), [{"text": " a ", "done": 1}, {"text": "b"}]) == [
        {"text": "a", "done": True}, {"text": "b", "done": False}]
    for bad, says in (({"text": "a"}, "list of items"), ([{"text": "x"}] * (rw.MAX_ITEMS + 1), "at most"),
                      (["a"], "must be an object"), ([{"text": "  "}], "needs text"),
                      ([{"text": "x" * (rw.MAX_ITEM_CHARS + 1)}], "characters")):
        with pytest.raises(ValidationError, match=says):
            rw._value(None, checklist, _spec(), bad)


def test_text_respects_its_columns_length():
    title = _field("text", title="Title", column=Column("t", String(5)))
    assert rw._value(None, title, _spec(), "  short ") == "short"
    with pytest.raises(ValidationError, match="longer than 5"):
        rw._value(None, title, _spec(), "too long")
    assert rw._value(None, _field("text"), _spec(), 42) == "42"


def test_an_edit_against_a_version_that_moved_on_is_refused():
    resource = SimpleNamespace(key="task", label="Tasks", singular="task")
    stamp = datetime(2027, 1, 1, 12, tzinfo=UTC)
    row = SimpleNamespace(id="r1", updated_at=stamp)
    rw._refuse_a_lost_race(resource, row, None)  # a client that did not read first
    rw._refuse_a_lost_race(resource, row, "2027-01-01T12:00:00Z")
    rw._refuse_a_lost_race(resource, row, "2027-01-01T12:00:00")  # naive means UTC
    with pytest.raises(ConflictError, match="Somebody else changed"):
        rw._refuse_a_lost_race(resource, row, (stamp - timedelta(seconds=5)).isoformat())
    with pytest.raises(ValidationError, match="must be a timestamp"):
        rw._refuse_a_lost_race(resource, row, "yesterday")


def test_the_payload_has_to_be_an_object():
    with pytest.raises(ValidationError, match="JSON object"):
        rw._object(["not", "a", "record"])
