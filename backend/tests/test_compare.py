"""Two or more records side by side (§47) — compare."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.services.records import compare_inputs
from tests.compare_support import COMPARE, PREFIX, _authenticate, pair  # noqa: F401


def test_a_comparison_needs_a_bearer_token(client):
    assert client.get(f"{COMPARE}?ids={uuid4()},{uuid4()}").status_code == 401


@pytest.mark.database
def test_it_returns_the_fields_that_agree_as_well(client, monkeypatch, pair):
    body = client.get(
        f"{COMPARE}?ids={','.join(pair)}", headers=_authenticate(monkeypatch)
    ).get_json()

    by_name = {row["name"]: row for row in body["fields"]}
    # The pair share a title and a priority and differ on status — and all
    # three are here, because the fields that match are the evidence that two
    # records are the same thing.
    assert by_name["title"]["differs"] is False
    assert by_name["priority"]["differs"] is False
    assert by_name["status"]["differs"] is True
    assert body["differing"] >= 1
    assert body["same"] >= 2
    assert body["differing"] + body["same"] == len(body["fields"])


@pytest.mark.database
def test_the_id_is_not_a_difference_worth_showing(client, monkeypatch, pair):
    body = client.get(
        f"{COMPARE}?ids={','.join(pair)}", headers=_authenticate(monkeypatch)
    ).get_json()
    # The one field guaranteed to differ and guaranteed not to matter.
    assert "id" not in {row["name"] for row in body["fields"]}


@pytest.mark.database
def test_the_columns_are_in_the_order_they_were_asked_for(client, monkeypatch, pair):
    headers = _authenticate(monkeypatch)
    forwards = client.get(f"{COMPARE}?ids={pair[0]},{pair[1]}", headers=headers).get_json()
    backwards = client.get(f"{COMPARE}?ids={pair[1]},{pair[0]}", headers=headers).get_json()

    # A comparison whose columns arrive in database order is one the reader has
    # to re-find their place in.
    assert [record["id"] for record in forwards["records"]] == pair
    assert [record["id"] for record in backwards["records"]] == list(reversed(pair))


@pytest.mark.database
def test_one_record_named_twice_is_not_compared_with_itself(client, monkeypatch, pair):
    headers = _authenticate(monkeypatch)
    body = client.get(
        f"{COMPARE}?ids={pair[0]},{pair[1]},{pair[0]}", headers=headers
    ).get_json()
    # De-duplicated rather than refused: otherwise the table would show nothing
    # differing and nothing wrong.
    assert len(body["records"]) == 2


@pytest.mark.database
def test_fewer_than_two_is_refused_by_name(client, monkeypatch, pair):
    headers = _authenticate(monkeypatch)
    for query in (f"?ids={pair[0]}", "?ids=", ""):
        response = client.get(f"{COMPARE}{query}", headers=headers)
        assert response.status_code == 400, query
        # One record compared with nothing is the detail page, and answering it
        # here would be a second, worse detail page.
        assert response.get_json()["details"]["minimum"] == compare_inputs.MIN_RECORDS


@pytest.mark.database
def test_more_than_the_cap_is_refused_with_both_numbers(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    ids = ",".join(str(uuid4()) for _ in range(compare_inputs.MAX_RECORDS + 2))
    response = client.get(f"{COMPARE}?ids={ids}", headers=headers)

    assert response.status_code == 400
    # Both numbers, so the reader can narrow rather than guess.
    assert response.get_json()["details"] == {
        "ids": compare_inputs.MAX_RECORDS + 2,
        "limit": compare_inputs.MAX_RECORDS,
    }


@pytest.mark.database
def test_a_record_that_has_gone_is_named_rather_than_dropped(client, monkeypatch, pair):
    headers = _authenticate(monkeypatch)
    gone = str(uuid4())
    response = client.get(f"{COMPARE}?ids={pair[0]},{gone}", headers=headers)

    assert response.status_code == 404
    # Named, because "one of these no longer exists" is the answer for a
    # comparison started from a list somebody has since changed. Dropping it
    # silently would compare one record with nothing.
    assert response.get_json()["details"]["missing"] == [gone]


@pytest.mark.database
def test_a_dataset_nobody_publishes_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.get(
        f"{PREFIX}/api/records/nonesuch/compare?ids={uuid4()},{uuid4()}", headers=headers
    )
    assert response.status_code == 400


def test_two_values_that_read_the_same_are_the_same():
    """The comparison is on the value the page draws.

    A pure test because it is the one rule that cannot be seen from a fixture:
    a list from a JSONB column is not hashable, and two lists with the same
    contents have to count as equal or every record with tags would differ from
    every other one.
    """
    assert compare_inputs._comparable(["a", "b"]) == compare_inputs._comparable(["a", "b"])
    assert compare_inputs._comparable({"x": 1}) == compare_inputs._comparable({"x": 1})
    assert compare_inputs._comparable(["a"]) != compare_inputs._comparable(["b"])
