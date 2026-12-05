"""The background job queue (§23): jobs retrying job."""

from __future__ import annotations

from tests.jobs_support import (  # noqa: F401
    JOBS,
    _authenticate,
    _job,
    pytestmark,
)


def test_a_cancelled_job_measures_how_long_it_ran(client, monkeypatch):
    """A cancelled job with no duration reads as one that never started, which
    is a different thing from one somebody stopped."""
    headers = _authenticate(monkeypatch)
    job_id = _job(status="RUNNING", duration_ms=None)
    body = client.post(f"{JOBS}/{job_id}/cancel", headers=headers).get_json()
    assert body["duration_ms"] is not None
    assert body["duration_ms"] >= 0


def test_a_finished_job_cannot_be_cancelled_through_the_api(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    job_id = _job(status="SUCCEEDED")

    answer = client.post(f"{JOBS}/{job_id}/cancel", headers=headers)
    assert answer.status_code == 409
    assert "nothing left to stop" in answer.get_json()["message"]


def test_a_queued_job_can_be_cancelled_before_it_starts(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    job_id = _job(status="QUEUED", started_at=None, duration_ms=None)
    body = client.post(f"{JOBS}/{job_id}/cancel", headers=headers).get_json()
    assert body["status"] == "CANCELLED"
    # Never started, so there is no duration to invent.
    assert body["duration_ms"] is None
