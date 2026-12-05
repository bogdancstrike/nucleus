"""Report documents: report documents datasets."""

from __future__ import annotations

import pytest

from tests.report_documents_support import DOCUMENTS, _authenticate, _erase, document  # noqa: F401


@pytest.mark.database
def test_a_document_can_be_composed_from_what_a_dataset_declares(client, monkeypatch):
    """The empty document is honest and it is still a blank page (§28).

    Somebody who wants "the monthly orders report" would otherwise have to
    choose eight blocks, name a grouping for each, and know which are worth
    having before seeing one. This composes the report they would have written
    — and every part of it comes from a *declaration*: `Insight`s for the
    numbers, `dimensions` for the charts, `default_columns` for the table.
    Nothing is invented, so a dataset that gains a field gains a section.
    """
    headers = _authenticate(monkeypatch)
    response = client.post(
        f"{DOCUMENTS}/compose", json={"entity": "order"}, headers=headers
    )
    assert response.status_code == 201, response.get_json()
    document = response.get_json()

    try:
        kinds = [block["kind"] for block in document["blocks"]]
        # A report, not a pile of blocks: it opens with prose, states where
        # things stand, shows the shape, and ends with the records.
        assert kinds[:3] == ["HEADING", "TEXT", "METRICS"]
        assert "CHART" in kinds
        assert kinds[-1] == "TABLE"

        charts = [block for block in document["blocks"] if block["kind"] == "CHART"]
        assert charts, "a dataset that declares groupings gets a chart for them"
        for chart in charts:
            assert chart["entity"] == "order"
            assert chart["dimension"], "a chart block names what it groups by"

        # The table draws the dataset's own default columns rather than a list
        # this function chose.
        table = document["blocks"][-1]
        assert table["entity"] == "order"
        assert table["columns"], "the table names columns the dataset declared"

        # And it renders — which is the property that matters, because a
        # generator whose output cannot be exported has produced a draft
        # nobody can use.
        pdf = client.post(
            f"{DOCUMENTS}/{document['id']}/render", json={"format": "pdf"}, headers=headers
        )
        assert pdf.status_code == 200, pdf.get_data()[:200]
        assert pdf.data.startswith(b"%PDF")
    finally:
        _erase(document["id"])


@pytest.mark.database
def test_a_chart_block_composes_its_own_question(client, monkeypatch):
    """`REPORT` draws something already saved, which is useless when it is not.

    A table block was always allowed to name a dataset and a sort; there is no
    reason a chart may not name a dataset and a grouping. One compiler answers
    both, so a document cannot disagree with the chart builder about what the
    same grouping means.
    """
    headers = _authenticate(monkeypatch)
    created = client.post(DOCUMENTS, json={"name": "Charted"}, headers=headers).get_json()
    try:
        saved = client.put(
            f"{DOCUMENTS}/{created['id']}",
            json={
                "blocks": [
                    {
                        "id": "b1",
                        "kind": "CHART",
                        "entity": "order",
                        "dimension": "channel",
                        "aggregation": "count",
                        "chart": "bar",
                        "period": "all_time",
                    }
                ]
            },
            headers=headers,
        )
        assert saved.status_code == 200, saved.get_json()
        block = saved.get_json()["blocks"][0]
        assert block["chart"] == "bar"
        assert block["dimension"] == "channel"

        # A picture the platform cannot draw falls back rather than being
        # stored — a block naming a shape nothing renders is a block that
        # renders an apology.
        odd = client.put(
            f"{DOCUMENTS}/{created['id']}",
            json={"blocks": [{"id": "b1", "kind": "CHART", "entity": "order", "chart": "sankey"}]},
            headers=headers,
        )
        assert odd.get_json()["blocks"][0]["chart"] == "bar"

        # With no image captured, the export carries the numbers instead — the
        # honest degradation, because the numbers are the point.
        pdf = client.post(
            f"{DOCUMENTS}/{created['id']}/render", json={"format": "pdf"}, headers=headers
        )
        assert pdf.status_code == 200
        assert pdf.data.startswith(b"%PDF")
    finally:
        _erase(created["id"])
