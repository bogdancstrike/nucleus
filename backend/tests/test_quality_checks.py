"""Data quality (§65): quality checks."""

from __future__ import annotations

import pytest

from src.core.vocabulary import QUALITY_SEVERITY
from src.services.records import quality
from src.services.records.explorer import resource_for
from tests.quality_support import QUALITY, _authenticate  # noqa: F401


def test_every_check_says_what_is_wrong_why_and_what_to_do():
    """A finding with no remedy is a complaint.

    Asserted over the whole catalogue rather than one example, because the
    failure mode is a check added later with a title and nothing else — which
    is a page that tells somebody there is a problem and leaves them there.
    """
    for check in quality.catalogue():
        assert check.title, check.key
        assert len(check.why) > 40, check.key
        assert len(check.fix) > 10, check.key
        assert check.severity in QUALITY_SEVERITY, check.key


def test_every_check_names_a_dataset_that_exists():
    # A check against a dataset nobody publishes is a check nothing can run,
    # and it would be counted as passing.
    keys = {check.resource for check in quality.catalogue()}
    for key in keys:
        assert resource_for(key) is not None


def test_no_two_checks_share_a_key():
    keys = [check.key for check in quality.catalogue()]
    # The key is the anchor the page renders and a link addresses; two checks
    # sharing one would make the second unreachable.
    assert len(set(keys)) == len(keys)


def test_a_check_is_either_a_filter_or_a_predicate_and_never_both():
    """The distinction the page draws.

    A check with both would be counted one way and linked another, which is the
    exact disagreement this design exists to prevent.
    """
    for check in quality.catalogue():
        if check.predicate is not None:
            assert check.filters == {}, check.key
        else:
            assert check.filters, check.key


def test_every_severity_is_used_by_something():
    # A grade nothing ever carries is a grade the page renders untested, and a
    # legend with an entry nobody sees.
    used = {check.severity for check in quality.catalogue()}
    assert used == set(QUALITY_SEVERITY)


def test_a_contradiction_is_graded_critical():
    """CRITICAL is reserved for a state that cannot be true.

    Not for "a lot of rows": one order shipped and never paid matters more than
    four hundred missing phone numbers, and grading by volume would bury it.
    """
    by_key = {check.key: check for check in quality.catalogue()}
    assert by_key["order_shipped_unpaid"].severity == "CRITICAL"
    assert by_key["ticket_resolved_without_moment"].severity == "CRITICAL"
    # And a gap is not: nobody has done anything impossible by leaving a
    # customer unassigned.
    assert by_key["customer_no_manager"].severity == "WARNING"


def test_the_checks_need_a_bearer_token(client):
    assert client.get(QUALITY).status_code == 401
    assert client.get(f"{QUALITY}/ticket").status_code == 401


@pytest.mark.database
def test_reading_a_list_is_enough_to_be_told_it_contradicts_itself(client, monkeypatch):
    # `records.view` and nothing narrower: what this returns is a count of rows
    # the reader can already see. A separate permission would let an
    # installation grant somebody a list and withhold the news about it.
    _authenticate(monkeypatch, "user", "viewer")
    response = client.get(QUALITY, headers={"Authorization": "Bearer quality-user"})
    assert response.status_code == 200
    assert response.get_json()["totals"]["checks"] == len(quality.catalogue())


@pytest.mark.database
def test_a_dataset_nobody_publishes_is_refused_by_name(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    # A refusal rather than an empty page, which looks exactly like a clean
    # bill of health for a dataset that does not exist. 400 and not 404,
    # because the answer names the datasets that *do* exist and the caller has
    # usually mistyped one of them.
    for url in (f"{QUALITY}?resource_type=nonesuch", f"{QUALITY}/nonesuch"):
        response = client.get(url, headers=headers)
        assert response.status_code == 400, url
        assert "available" in response.get_json()["details"], url


@pytest.mark.database
def test_the_page_reports_the_checks_that_passed_as_well(client, monkeypatch):
    """A page listing only problems cannot be told from one whose checks broke."""
    body = client.get(QUALITY, headers=_authenticate(monkeypatch)).get_json()

    assert len(body["findings"]) == len(quality.catalogue())
    assert body["totals"]["checks"] == len(body["findings"])
    assert body["totals"]["failing"] == sum(
        1 for finding in body["findings"] if finding["count"] > 0
    )
    # The seeded dataset really does contain problems, so this suite is
    # asserting against something rather than against an empty database.
    assert body["totals"]["failing"] > 0
