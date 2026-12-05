"""The query-builder tree, compiled and described (§4, §51) — rules."""

from __future__ import annotations

import pytest

from src.core.http.errors import ValidationError
from src.core.data.query import OPERATORS, OPERATORS_BY_KIND, canonical_operator
from src.core.data.rules import MAX_DEPTH, MAX_RULES, compile_tree, describe_tree, rule_count
from tests.rules_support import FIELDS, group, rule, sql_of  # noqa: F401


def test_the_inspector_names_every_field_and_operator_the_sql_uses():
    """The inspector's promise is that it cannot describe a different query
    from the one that ran, so both readings must mention the same fields."""
    tree = group(
        "AND",
        rule("status", "select_equals", "OPEN"),
        group(
            "OR",
            rule("score", "greater", 10),
            rule("title", "like", "migration"),
            negated=True,
        ),
    )

    described = describe_tree(tree, FIELDS)
    statement = sql_of(tree)

    for column in ("status", "score", "title"):
        assert column in statement
    for label in ("Status", "Score", "Title"):
        assert label in described
    assert "=" in described and "contains" in described and ">" in described
    assert "NOT" in described and "NOT" in statement.upper()


def test_the_field_catalogue_publishes_only_operators_the_compiler_accepts():
    """The builder is generated from `describe()`; an operator published there
    that `build_predicate` refuses would be a rule nobody can complete."""
    for described in FIELDS.describe():
        allowed = OPERATORS_BY_KIND[described["kind"]]
        assert described["operators"], f"{described['name']} publishes no operators"
        for operator in described["operators"]:
            assert operator in OPERATORS
            assert operator in allowed
            # Reachable from the wire spelling the frontend sends, too.
            assert canonical_operator(operator) == operator


def test_every_operator_in_the_vocabulary_belongs_to_some_kind():
    covered = set().union(*OPERATORS_BY_KIND.values())
    assert covered == set(OPERATORS)


@pytest.mark.parametrize(
    "tree",
    [
        pytest.param(None, id="no tree"),
        pytest.param(group("AND"), id="empty group"),
        pytest.param(group("AND", {"type": "rule", "properties": {}}), id="no field yet"),
        pytest.param(group("AND", rule("status", "select_equals")), id="no value yet"),
        pytest.param(group("AND", rule("title", "like", "")), id="blank value"),
    ],
)
def test_an_unfinished_rule_narrows_nothing_rather_than_failing(tree):
    assert compile_tree(tree, FIELDS) is None
    assert describe_tree(tree, FIELDS).strip() == ""


def test_a_finished_rule_beside_an_unfinished_one_still_applies():
    tree = group("AND", rule("status", "select_equals", "OPEN"), {"type": "rule", "properties": {}})

    statement = sql_of(tree)

    assert "status" in statement and "OPEN" in statement


def test_a_tree_deeper_than_the_limit_is_refused_with_a_message():
    tree = rule("status", "select_equals", "OPEN")
    for _ in range(MAX_DEPTH + 1):
        tree = group("AND", tree)

    with pytest.raises(ValidationError) as failure:
        compile_tree(tree, FIELDS)

    assert "nest at most" in str(failure.value)


def test_a_tree_with_more_rules_than_the_limit_is_refused_with_the_number():
    """The other half of the limit, and the one a *saved* search can reach.

    Depth is bounded because a compiler recurses; the rule *count* is bounded
    because a tree of a thousand `OR`s is a query plan nobody can serve — and
    unlike depth it arrives flat, from a builder somebody held a key down in
    or from a saved search that grew a rule at a time.
    """
    flat = group("OR", *(rule("score", "equal", str(index)) for index in range(MAX_RULES + 1)))

    with pytest.raises(ValidationError) as failure:
        compile_tree(flat, FIELDS)

    assert str(MAX_RULES) in str(failure.value)
    # And the count itself is right at the boundary, so the limit is a limit
    # rather than an off-by-one.
    assert rule_count(flat) == MAX_RULES + 1
    assert compile_tree(
        group("OR", *(rule("score", "equal", str(index)) for index in range(MAX_RULES))), FIELDS
    ) is not None


def test_an_unknown_field_names_what_is_available():
    with pytest.raises(ValidationError) as failure:
        compile_tree(rule("secret", "equal", "x"), FIELDS)

    assert failure.value.details["available"] == sorted(FIELDS.by_name)


def test_rule_count_matches_what_a_saved_search_shows():
    tree = group("AND", rule("status", "select_equals", "OPEN"),
                 group("OR", rule("score", "greater", 1), rule("score", "less", 9)))

    assert rule_count(tree) == 3
