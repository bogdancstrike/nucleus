"""`core/data/query.py`: query matrix value."""

from __future__ import annotations

import pytest

from src.core.data.query import OPERATORS, OPERATORS_BY_KIND, build_predicate
from tests.query_support import (  # noqa: F401
    SAMPLE,
    matching,
    probe,
    spec,
)


@pytest.mark.database
@pytest.mark.parametrize(
    ("kind", "operator"),
    [
        (kind, operator)
        for kind, operators in sorted(OPERATORS_BY_KIND.items())
        for operator in sorted(operators)
    ],
)
def test_every_operator_a_kind_claims_runs_on_that_kind(kind, operator, spec, matching):
    """The catalogue tells the query builder which operators a column accepts.

    `FieldSet.describe` publishes `OPERATORS_BY_KIND` straight to the frontend,
    so a pair in that table which PostgreSQL refuses is a 500 the *product*
    invited by advertising it. Asserted by running each one, because the
    failures here are database errors — casting a UUID column with `lower()`,
    comparing a JSONB to a number — and no amount of reading catches those.
    """
    field = next(one for one in spec.fields if one.kind == kind)
    value = SAMPLE[kind]
    # `between` is the one operator that needs two values to mean anything.
    raw = f"{value},{value}" if operator == "between" else value
    matching(build_predicate(field, operator, raw))


@pytest.mark.database
def test_the_matrix_covers_the_vocabulary(spec):
    """Every operator in `OPERATORS` appears somewhere in `OPERATORS_BY_KIND`.

    Otherwise the matrix above passes while an operator the filter bar accepts
    is claimed by no kind at all — testable and untested.
    """
    claimed = {operator for operators in OPERATORS_BY_KIND.values() for operator in operators}
    assert claimed == set(OPERATORS)
    # And every kind in the table is a kind some field can be declared as.
    assert set(OPERATORS_BY_KIND) == {one.kind for one in spec.fields} | {"text"}


@pytest.mark.database
@pytest.mark.parametrize("operator", ["ne", "not_in", "not"])
def test_excluding_a_value_keeps_the_rows_that_have_none(operator, spec, matching):
    """Row 3 has no name, so it is not "a row named Ana Pop"."""
    field = spec.by_name["name"]
    assert 3 in matching(build_predicate(field, operator, "Ana Pop"))


@pytest.mark.database
def test_excluding_an_enum_value_keeps_the_rows_that_have_none(spec, matching):
    # The same claim one kind over, because the exact-comparison branch is a
    # different one from the text branch — `notin_` on a NULL column is where
    # SQL's three-valued logic bites.
    assert matching(build_predicate(spec.by_name["status"], "not_in", "OPEN")) == [2, 3, 4]


@pytest.mark.database
def test_empty_means_empty_or_absent(spec, matching):
    """A NULL name and an empty-string name are the same absence."""
    assert matching(build_predicate(spec.by_name["name"], "empty", "")) == [3, 4]
    # And `not_empty` is exactly the complement, which is what makes the pair
    # usable as a two-way filter rather than two overlapping ones.
    assert matching(build_predicate(spec.by_name["name"], "not_empty", "")) == [1, 2]
    # An empty *collection* is an absence too. This is what the matrix found:
    # an array column is compared as its rendered text, an empty array renders
    # as `{}`, and a length test called that a value — so "records with no
    # tags" answered only the rows whose column was NULL (§37).
    assert matching(build_predicate(spec.by_name["tags"], "empty", "")) == [3, 4]
    assert matching(build_predicate(spec.by_name["tags"], "not_empty", "")) == [1, 2]
    assert matching(build_predicate(spec.by_name["meta"], "empty", "")) == [3, 4]


@pytest.mark.database
def test_empty_on_a_kind_with_no_empty_value_means_null(spec, matching):
    # A number has no "" — 0 is a value, and a filter that treated it as
    # absence would hide row 4 from a reader asking for rows *with* a score.
    assert matching(build_predicate(spec.by_name["score"], "empty", "")) == [3]
    assert matching(build_predicate(spec.by_name["score"], "not_empty", "")) == [1, 2, 4]


@pytest.mark.database
def test_text_equality_ignores_case(spec, matching):
    assert matching(build_predicate(spec.by_name["name"], "eq", "ANA POP")) == [1, 2]
    # `in` is the same comparison over several values, and gets the same rule.
    assert matching(build_predicate(spec.by_name["name"], "in", "ana POP")) == [1, 2]


@pytest.mark.database
def test_text_operators_select_what_they_say(spec, matching):
    field = spec.by_name["name"]
    assert matching(build_predicate(field, "contains", "na po")) == [1, 2]
    assert matching(build_predicate(field, "starts", "ana")) == [1, 2]
    assert matching(build_predicate(field, "ends", "pop")) == [1, 2]
    assert matching(build_predicate(field, "not", "ana")) == [3, 4]


@pytest.mark.database
def test_number_operators_compare_numerically(spec, matching):
    field = spec.by_name["score"]
    # Not as text: "50" < "6" as a string, and a score filter that sorted
    # lexicographically would be wrong in a way nobody notices until it is
    # a money column.
    assert matching(build_predicate(field, "gt", "6")) == [2]
    assert matching(build_predicate(field, "lte", "5")) == [1, 4]
    assert matching(build_predicate(field, "between", "1,49")) == [1]
    # Reversed bounds are a slip, not an empty answer.
    assert matching(build_predicate(field, "between", "49,1")) == [1]
