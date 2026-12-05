"""Data quality (§65): quality links."""

from __future__ import annotations

import pytest

from src.core.data.query import apply_filters, count_of
from src.services.records import quality
from src.services.records.explorer import _base_statement, resource_for
from tests.quality_support import PREFIX, QUALITY, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_count_and_its_link_are_the_same_question(client, monkeypatch):
    """The property the whole design rests on.

    Each filterable check is counted through `apply_filters` and *linked*
    through the same filters, so the number on the page and the rows the link
    opens come from one statement. This runs the list's own query with the
    check's filters and compares — a check counted one way and linked another
    would disagree here rather than on somebody's screen.
    """
    from src.core.data.db import session_scope

    body = client.get(QUALITY, headers=_authenticate(monkeypatch)).get_json()
    findings = {finding["key"]: finding for finding in body["findings"]}

    with session_scope() as session:
        for check in quality.catalogue():
            if not check.linkable:
                continue
            resource = resource_for(check.resource)
            listed = count_of(
                session,
                apply_filters(_base_statement(resource), dict(check.filters), resource.fields),
            )
            assert findings[check.key]["count"] == listed, check.key
            # And the link is those filters, `f.`-prefixed the way the entity
            # pages carry them.
            for name, value in check.filters.items():
                # Comparable at all because the relative moments are rounded to
                # the day: a link carrying microseconds is an address that
                # means something different every time the page is opened, and
                # two calls a millisecond apart produced two different ones.
                assert f"f.{name}={value}" in findings[check.key]["link"], check.key


@pytest.mark.database
def test_a_check_a_filter_cannot_express_names_records_instead(client, monkeypatch):
    body = client.get(QUALITY, headers=_authenticate(monkeypatch)).get_json()
    overspent = next(
        finding for finding in body["findings"] if finding["key"] == "project_overspent"
    )

    # No link, because `spent > budget` compares two columns and the filter
    # vocabulary compares a column to a value. A link would open the wrong rows.
    assert overspent["link"] == ""
    assert "two columns" in overspent["why_no_link"]
    if overspent["count"]:
        assert overspent["sample"]
        assert len(overspent["sample"]) <= quality.SAMPLE
        # Each named record opens on its own page, so the finding is actionable
        # without a list.
        for entry in overspent["sample"]:
            assert entry["path"].startswith("/projects/")


@pytest.mark.database
def test_a_deleted_record_is_not_a_data_quality_problem(client, monkeypatch):
    """The soft-delete rule is the list's, not a second one.

    A quality report counting deleted rows would report problems nobody can
    open — and this suite creates and deletes records, so it would grow its own
    findings run after run.
    """
    from src.core.data.db import session_scope
    from src.models.business import Ticket
    from src.models.platform import ActivityEntry, AuditLog

    headers = _authenticate(monkeypatch)

    def unassigned() -> int:
        body = client.get(f"{QUALITY}?resource_type=ticket", headers=headers).get_json()
        return next(
            finding["count"]
            for finding in body["findings"]
            if finding["key"] == "ticket_unassigned_open"
        )

    before = unassigned()
    created = client.post(
        f"{PREFIX}/api/records/ticket",
        json={
            "subject": "Quality probe", "description": "Created by the quality test.",
            "status": "OPEN", "priority": "NORMAL", "severity": "MINOR",
            "category": "SUPPORT", "channel": "EMAIL",
        },
        headers=headers,
    )
    assert created.status_code == 201, created.get_json()
    ticket_id = created.get_json()["id"]

    try:
        # It has no assignee, so it is a finding while it exists.
        assert unassigned() == before + 1
        assert client.delete(
            f"{PREFIX}/api/records/ticket/{ticket_id}", headers=headers
        ).status_code == 200
        assert unassigned() == before
    finally:
        with session_scope() as session:
            session.query(ActivityEntry).filter(
                ActivityEntry.resource_id == ticket_id
            ).delete(synchronize_session=False)
            session.query(AuditLog).filter(AuditLog.resource_id == ticket_id).delete(
                synchronize_session=False
            )
            session.query(Ticket).filter(Ticket.id == ticket_id).delete(
                synchronize_session=False
            )
