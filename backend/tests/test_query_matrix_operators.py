"""`core/data/query.py`: query matrix operators."""

from __future__ import annotations

import pytest

from src.core.http.errors import ValidationError
from src.core.data.query import MAX_FILTER_VALUES, Field, build_predicate, canonical_operator
from tests.query_support import (  # noqa: F401
    ONE,
    TWO,
    matching,
    probe,
    spec,
)


@pytest.mark.database
def test_datetime_operators_accept_dates_and_instants(spec, matching):
    field = spec.by_name["at"]
    assert matching(build_predicate(field, "before", "2026-02-01")) == [1]
    assert matching(build_predicate(field, "after", "2026-02-01")) == [2, 4]
    assert matching(build_predicate(field, "between", "2026-01-01,2026-02-28")) == [1, 2]
    # A bare date means midnight UTC, so a naive boundary can be compared with
    # a timestamptz column at all.
    assert matching(build_predicate(field, "gte", "2026-03-05")) == [4]


@pytest.mark.database
def test_bool_and_uuid_operators(spec, matching):
    assert matching(build_predicate(spec.by_name["flag"], "eq", "true")) == [1, 4]
    assert matching(build_predicate(spec.by_name["flag"], "ne", "true")) == [2, 3]
    assert matching(build_predicate(spec.by_name["ref"], "in", f"{ONE},{TWO}")) == [1, 2]


@pytest.mark.database
def test_json_and_array_are_compared_as_their_rendered_text(spec, matching):
    # Cheap enough for a filter nobody runs in a loop, and the alternative is a
    # generated column plus a migration per filter — the reasoning `Field`
    # gives. What matters here is that it *works* on both kinds.
    assert matching(build_predicate(spec.by_name["meta"], "contains", '"a": 1')) == [1]
    assert matching(build_predicate(spec.by_name["tags"], "contains", "x")) == [1]


@pytest.mark.database
def test_an_operator_a_kind_cannot_honour_is_refused_with_the_alternatives(spec):
    with pytest.raises(ValidationError) as raised:
        build_predicate(spec.by_name["score"], "contains", "5")
    # The message names the field, its kind and what it *can* do: a refusal
    # that only says "no" sends somebody to read the source.
    assert "score" in str(raised.value)
    assert "between" in str(raised.value)


def test_an_unknown_operator_names_the_vocabulary():
    with pytest.raises(ValidationError) as raised:
        canonical_operator("sounds_like")
    assert "starts" in str(raised.value)


def test_the_query_builders_spellings_map_onto_the_same_operators():
    # The frontend library sends its own names; the SQL layer never learns
    # them. Two spellings of one operator is how a filter ends up meaning
    # different things in the two places it can be built.
    assert canonical_operator("select_any_in") == "in"
    assert canonical_operator("NOT_LIKE") == "not"
    assert canonical_operator("is_null") == "empty"


def test_a_filter_value_can_be_neither_endless_nor_a_pasted_column():
    field = Field("name", None)
    with pytest.raises(ValidationError):
        build_predicate(field, "eq", "x" * 501)
    with pytest.raises(ValidationError):
        build_predicate(field, "in", ",".join(["x"] * (MAX_FILTER_VALUES + 1)))


@pytest.mark.database
def test_a_value_of_the_wrong_type_is_a_refusal_not_a_database_error(spec):
    for name, value in (("score", "high"), ("at", "yesterday"), ("ref", "not-a-uuid")):
        with pytest.raises(ValidationError):
            build_predicate(spec.by_name[name], "eq", value)
