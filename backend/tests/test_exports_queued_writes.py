"""Exports that exist as things rather than as responses (§30): exports queued writes."""

from __future__ import annotations

import csv
import io
import json

from src.core.runtime import background
from src.core.files import export as writer
from tests.exports_support import (  # noqa: F401
    EXPORTS,
    RESOURCE,
    _authenticate,
    pytestmark,
)


def test_the_mechanism_is_named_rather_than_assumed():
    # Three quite different things hide behind the word "background", and an
    # operator reading a slow export needs to know which one they have.
    assert background.mechanism() in background.MECHANISMS
    with background.synchronous():
        assert background.mechanism() == "inline"


def test_synchronous_runs_the_work_before_spawn_returns():
    ran: list[str] = []
    with background.synchronous():
        used = background.spawn(lambda: ran.append("yes"), name="test")
    assert used == "inline"
    assert ran == ["yes"], "synchronous() has to finish the work, not schedule it"


def test_a_raising_callable_does_not_escape_spawn():
    # There is no caller left to catch anything by the time this runs, so the
    # contract is that `spawn` swallows and logs. A background mechanism that
    # let an exception out would take the greenlet with it.
    def boom() -> None:
        raise RuntimeError("no")

    with background.synchronous():
        assert background.spawn(boom, name="test") == "inline"


def test_write_to_counts_the_rows_it_wrote():
    columns = [writer.Column("a", "A"), writer.Column("b", "B")]
    rows = [{"a": 1, "b": "x"}, {"a": 2, "b": "y"}, {"a": 3, "b": "z"}]
    buffer = io.BytesIO()

    written = writer.write_to(buffer, iter(rows), columns, fmt="csv")

    # The count is the file's, which is the whole reason it is returned rather
    # than taken from the query that produced the rows.
    assert written == 3
    body = buffer.getvalue().decode("utf-8-sig")
    assert list(csv.reader(io.StringIO(body)))[0] == ["A", "B"]
    assert len(list(csv.reader(io.StringIO(body)))) == 4


def test_write_to_produces_json_that_parses():
    columns = [writer.Column("a", "A")]
    buffer = io.BytesIO()
    writer.write_to(buffer, iter([{"a": None}, {"a": 2}]), columns, fmt="json")
    # `null` rather than `""`: a consumer parsing JSON should not have to guess
    # whether an empty string meant a missing value.
    assert json.loads(buffer.getvalue()) == [{"a": None}, {"a": 2}]


def test_write_to_produces_a_workbook_openpyxl_can_read():
    from openpyxl import load_workbook

    columns = [writer.Column("a", "A")]
    buffer = io.BytesIO()
    assert writer.write_to(buffer, iter([{"a": 7}]), columns, fmt="xlsx") == 1
    buffer.seek(0)
    sheet = load_workbook(buffer).active
    assert [cell.value for cell in next(sheet.iter_rows())] == ["A"]


def test_an_estimate_says_whether_it_streams_or_has_to_be_queued(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.post(
        f"{EXPORTS}/estimate", json={"resource_type": RESOURCE, "format": "csv"}, headers=headers
    )
    assert answer.status_code == 200
    body = answer.get_json()

    assert body["rows"] > 0, "the seed has no tickets"
    # The seeded dataset is far below the streaming ceiling, so a page should
    # offer the immediate download and not add a step.
    assert body["can_stream"] is True
    assert body["can_queue"] is True
    assert body["too_large"] is False
    assert body["streams_up_to"] == writer.MAX_ROWS


def test_an_estimate_counts_the_filtered_question_not_the_table(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    whole = client.post(
        f"{EXPORTS}/estimate", json={"resource_type": RESOURCE}, headers=headers
    ).get_json()
    narrowed = client.post(
        f"{EXPORTS}/estimate",
        json={"resource_type": RESOURCE, "filters": {"status": "OPEN"}},
        headers=headers,
    ).get_json()

    assert narrowed["rows"] < whole["rows"], "the filter did not reach the count"
    assert "status" in narrowed["description"]
