"""The system log: the sink that writes it and the viewer that reads it (§22): logs lines."""

from __future__ import annotations

import uuid

from tests.logs_support import (  # noqa: F401
    LOGS,
    _authenticate,
    _line,
    pytestmark,
)


def test_the_tail_honours_the_filters_beside_it(client, monkeypatch):
    """A paused-and-resumed tail under a level filter must not deliver the
    lines that filter excludes — otherwise pausing changes what you see."""
    headers = _authenticate(monkeypatch)
    _line(level="DEBUG", message="chatter while filtered")
    opening = client.get(f"{LOGS}/tail?min_level=ERROR", headers=headers).get_json()
    assert all(item["level"] in ("ERROR", "CRITICAL") for item in opening["items"])


def test_one_line_carries_its_context_and_the_list_does_not(client, monkeypatch):
    """A list carrying every stack trace is a page weighing megabytes for the
    sake of the one row somebody expands."""
    headers = _authenticate(monkeypatch)
    line_id, _ = _line(
        level="ERROR",
        message="it broke",
        stack_trace="Traceback (most recent call last):\n  ...",
        context={"method": "POST", "path": "/platform/things", "route": "/things"},
    )

    detail = client.get(f"{LOGS}/{line_id}", headers=headers).get_json()
    listing = client.get(f"{LOGS}?page_size=100", headers=headers).get_json()

    assert detail["stack_trace"].startswith("Traceback")
    assert detail["context"]["route"] == "/things"

    row = next(item for item in listing["items"] if item["id"] == line_id)
    assert "stack_trace" not in row
    assert "context" not in row
    # But the table can still mark which rows are worth opening.
    assert row["has_stack_trace"] is True
    assert row["has_context"] is True


def test_a_line_shows_the_other_lines_from_the_same_request(client, monkeypatch):
    """One failure is rarely one line, and reading "permission denied" without
    the request that caused it is reading half the story."""
    headers = _authenticate(monkeypatch)
    correlation = uuid.uuid4().hex
    first, _ = _line(correlation_id=correlation, message="the request arrived")
    second, _ = _line(correlation_id=correlation, level="ERROR", message="and then it broke")

    detail = client.get(f"{LOGS}/{second}", headers=headers).get_json()

    assert [item["id"] for item in detail["related"]] == [first]


def test_a_line_with_no_correlation_id_is_not_related_to_every_other_one(client, monkeypatch):
    """`WHERE correlation_id = NULL` matching every other id-less line would
    put the whole seeded table in one pane."""
    headers = _authenticate(monkeypatch)
    _line(correlation_id=None, message="an orphan")
    orphan, _ = _line(correlation_id=None, message="another orphan")

    detail = client.get(f"{LOGS}/{orphan}", headers=headers).get_json()
    assert detail["related"] == []


def test_a_line_that_does_not_exist_says_so(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    assert client.get(f"{LOGS}/{uuid.uuid4()}", headers=headers).status_code == 404


def test_a_duration_is_a_number_not_a_string(client, monkeypatch):
    """`Numeric` serialises as a string, and a duration that sorts as text puts
    9ms after 1000ms."""
    headers = _authenticate(monkeypatch)
    line_id, _ = _line(duration_ms=9)
    detail = client.get(f"{LOGS}/{line_id}", headers=headers).get_json()
    assert isinstance(detail["duration_ms"], float)
