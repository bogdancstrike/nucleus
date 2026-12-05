"""The seed, checked without a database: seed determinism report."""

from __future__ import annotations

from src.seed import runner
from tests.seed_support import world  # noqa: F401


def test_every_seeded_report_can_actually_be_run(world):
    """A saved report the compiler rejects is a row that fails on being opened.

    This is the test that should have existed. The generator drew its
    dimensions from a literal ``("region", "status", "owner", "month", …)`` and
    its measures from ``("count", "total", "average", "median", "sum")``; no
    dataset declares `region`, `owner` or `month`, and `total`, `average` and
    `median` are not aggregations. So every seeded report named something that
    does not exist, and `/reports` opened on "region cannot be grouped by" —
    found by a screenshot, not by the suite.

    Asserted against the same declarations the compiler resolves against, so
    the test cannot drift from the rule it is checking.
    """
    from src.services.analytics.analysis import (
        AGGREGATIONS,
        DIMENSION_KINDS,
        MEASURE_KINDS,
    )
    from src.services.records.explorer import resources

    catalogue = resources()
    assert world.reports, "the seed builds no reports at all"

    for report in world.reports:
        resource = catalogue.get(report.resource_type)
        assert resource is not None, f"{report.name} reports on {report.resource_type}"

        groupable = {
            field.name
            for field in resource.fields.fields
            if field.kind in DIMENSION_KINDS and field.filterable
        }
        measurable = {
            field.name for field in resource.fields.fields if field.kind in MEASURE_KINDS
        }

        # At most two: the compiler refuses a third outright.
        assert len(report.dimensions) <= 2, f"{report.name} groups by {report.dimensions}"
        for entry in report.dimensions:
            name = str(entry).partition(":")[0]
            assert name in groupable, f"{report.name} cannot group {report.resource_type} by {name}"

        for entry in report.metrics:
            aggregation, _, field = str(entry).partition(":")
            assert aggregation in AGGREGATIONS, f"{report.name} uses {aggregation}"
            if aggregation != "count":
                assert field in measurable, f"{report.name} cannot {aggregation} {field!r}"

        # `group_by` is a fourth opinion about the same question unless it is
        # one of the dimensions.
        assert report.group_by in {str(d).partition(":")[0] for d in report.dimensions}


def test_the_dataset_check_names_an_unrunnable_report():
    """`--check` has to *find* the defect above, not merely be right about it.

    A check nobody can trust is a check nobody runs, so the branch is exercised
    on a report built to be broken rather than only on a good dataset — where
    it would pass whether or not it looked.
    """
    from src.models.personal import Report

    broken = Report(
        name="Revenue by region",
        resource_type="order",
        dimensions=["region", "status", "channel"],
        metrics=["median"],
        group_by="region",
    )

    class _Session:
        """Just enough of a session for the check: it only scalars one query."""

        def scalars(self, _statement):
            return [broken]

    problems = runner._unrunnable_reports(_Session())
    joined = " | ".join(problems)
    assert "cannot group order by region" in joined
    assert "median is not an aggregation" in joined
    assert "more than two columns" in joined


def test_every_announcement_state_is_demonstrable(world):
    """A demo where a state cannot be seen is a demo of an untested filter.

    Left to the weights alone, the small-scale dataset produced no expired
    notice and no draft — so the author's list could not show a draft and the
    reader's list could not show that an expired one is hidden. The first four
    are now fixed, and this is what says so.
    """
    statuses = {item.status for item in world.announcements}
    assert {"PUBLISHED", "SCHEDULED", "DRAFT"} <= statuses

    # And one that is published but past its window, which is the state the
    # service *derives* rather than stores.
    expired = [
        item
        for item in world.announcements
        if item.status == "PUBLISHED" and item.expires_at and item.expires_at <= world.anchor
    ]
    assert expired, "no announcement has run out, so expiry is undemonstrable"


def test_exactly_one_announcement_is_pinned(world):
    """A list where everything is pinned has nothing pinned."""
    pinned = [item for item in world.announcements if item.is_pinned]
    assert len(pinned) == 1
    assert pinned[0].status == "PUBLISHED"
    assert pinned[0].expires_at is None or pinned[0].expires_at > world.anchor
