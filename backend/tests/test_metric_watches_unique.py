"""Anomaly alerts (§22): watch a metric and notify on a spike or a drop: metric watches unique."""

from __future__ import annotations

from uuid import uuid4

from src.services.analytics import metric_watches as service


def test_recipients_are_unique_and_parsed():
    class Row:
        owner_id = uuid4()
        recipient_ids = None

    row = Row()
    row.recipient_ids = [str(row.owner_id), str(uuid4())]
    assert len(service._recipients(row)) == 2
