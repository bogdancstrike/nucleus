"""The background job queue (§23): jobs detail."""

from __future__ import annotations

import uuid

from src.services.platform import jobs as service
from tests.jobs_support import (  # noqa: F401
    JOBS,
    _authenticate,
    _job,
    _read,
    pytestmark,
)


def test_the_listing_narrows_by_status(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.get(f"{JOBS}?status=FAILED&page_size=50", headers=headers).get_json()
    assert answer["items"]
    assert {row["status"] for row in answer["items"]} == {"FAILED"}


def test_a_jobs_detail_carries_its_payload_result_and_lines(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    job_id = _job(
        status="SUCCEEDED",
        progress=100,
        processed_units=100,
        failed_units=0,
        error_message=None,
        payload={"entity": "project", "format": "csv"},
        result={"rows": 100, "artifact": "exports/x.csv"},
    )
    detail = _read(client, headers, job_id)

    assert detail["payload"]["format"] == "csv"
    assert detail["result"]["rows"] == 100
    assert detail["log_lines"]
    assert detail["log_truncated"] is False


def test_a_runaway_jobs_lines_are_capped(client, monkeypatch):
    """A drawer is not a log viewer — `/admin/logs` is — and a job that logged
    ten thousand lines would otherwise *be* the response."""
    headers = _authenticate(monkeypatch)
    job_id = _job(
        log_lines=[{"at": None, "level": "INFO", "message": f"line {n}"} for n in range(400)]
    )
    detail = _read(client, headers, job_id)

    assert len(detail["log_lines"]) == service.MAX_LOG_LINES
    # And it says so, rather than quietly showing a prefix.
    assert detail["log_truncated"] is True


def test_a_job_that_does_not_exist_says_so(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    assert client.get(f"{JOBS}/{uuid.uuid4()}", headers=headers).status_code == 404


def test_an_id_that_is_not_a_uuid_names_the_field(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.get(f"{JOBS}/not-a-uuid", headers=headers)
    assert answer.status_code == 400
    assert "id" in answer.get_json()["message"]
