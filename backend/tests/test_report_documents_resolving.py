"""What each report-document block turns into, and what the files look like: report documents resolving."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from src.services.analytics import report_documents as docs
from tests.personas import as_each, principal
from tests.report_documents_blocks_support import DOCUMENTS, _data_url, _first_report_id, _png  # noqa: F401


@pytest.mark.database
def test_every_block_kind_resolves_or_says_why_not(app):
    from src.core.data.db import session_scope

    admin = principal(app, "admin")
    png = _png()
    with session_scope() as session:
        report_id = _first_report_id(session)
        from src.services.records import explorer

        fields = explorer.run(session, {"resource_type": "task", "page_size": 1}, principal=admin)["fields"]
        wide = [field["name"] for field in fields][:8]
        blocks = [
            {"id": "h", "kind": "HEADING", "text": "  Title  ", "level": 1},
            {"id": "e", "kind": "TEXT", "text": "   "},
            {"id": "d", "kind": "DIVIDER"}, {"id": "p", "kind": "PAGE_BREAK"}, {"id": "s", "kind": "SPACER"},
            {"id": "r0", "kind": "REPORT"},
            {"id": "r1", "kind": "REPORT", "report_id": "00000000-0000-0000-0000-000000000000"},
            {"id": "c0", "kind": "CHART"},
            {"id": "c1", "kind": "CHART", "entity": "task", "dimension": "no_such_field"},
            {"id": "c2", "kind": "CHART", "entity": "task", "dimension": "status", "show": "chart"},
            {"id": "c3", "kind": "CHART", "entity": "task", "dimension": "status", "show": "both",
             "stack": "priority", "caption": "Tasks"},
            {"id": "c4", "kind": "CHART", "entity": "task", "dimension": "status", "show": "chart"},
            {"id": "c5", "kind": "CHART", "entity": "task", "dimension": "status",
             "filters": {"status": "NO_SUCH_STATUS"}},
            {"id": "t0", "kind": "TABLE"},
            {"id": "t1", "kind": "TABLE", "entity": "nowhere"},
            {"id": "t2", "kind": "TABLE", "entity": "task", "limit": 3, "columns": wide},
            {"id": "t3", "kind": "TABLE", "entity": "task", "filters": {"status": "NO_SUCH_STATUS"}},
            {"id": "m0", "kind": "METRICS"},
            {"id": "m1", "kind": "METRICS", "entity": "nowhere"},
            {"id": "m2", "kind": "METRICS", "entity": "task", "caption": "Now"},
            {"id": "m3", "kind": "METRICS", "entity": "task", "metrics": ["no_such_metric"]},
        ]
        if report_id:
            blocks += [
                {"id": "r2", "kind": "REPORT", "report_id": str(report_id), "show": "both"},
                {"id": "r3", "kind": "REPORT", "report_id": str(report_id), "show": "chart"},
                {"id": "r4", "kind": "REPORT", "report_id": str(report_id), "show": "chart", "caption": "Mine"},
            ]
        images = {"c2": _data_url(png), "c3": _data_url(png), "r2": _data_url(png), "r4": _data_url(png),
                  "c4": "data:image/png;base64,broken"}
        out = docs.resolve(session, SimpleNamespace(blocks=blocks), principal=admin,
                           images=images, orientation="portrait")
        session.rollback()

    kinds = [piece["kind"] for piece in out]
    texts = " | ".join(str(piece.get("text", "")) for piece in out)
    assert out[0] == {"kind": "HEADING", "text": "Title", "level": 1}
    assert {"kind": "DIVIDER"} in out and {"kind": "PAGE_BREAK"} in out
    assert {"kind": "SPACER", "size": "medium"} in out
    for sentence in ("A report block with no report chosen.", "A chart block with no dataset chosen.",
                     "A table block with no dataset chosen.", "A metrics block with no dataset chosen.",
                     "This chart matched nothing.", "Nothing in task matched this block.",
                     "task declares no headline numbers.",
                     "The chart could not be captured, so its numbers are below."):
        assert sentence in texts, sentence
    assert texts.count("[") >= 4  # the reasons, in brackets: bad report, field, dataset ×2
    assert kinds.count("IMAGE") == (4 if report_id else 2)
    tables = [piece for piece in out if piece["kind"] == "TABLE"]
    narrowed = next(piece for piece in tables if len(piece["columns"]) == 6 and len(piece["rows"]) == 3)
    assert "2 more columns" in narrowed["note"] and "3 of" in narrowed["note"]
    metrics = next(piece for piece in out if piece["kind"] == "METRICS")
    assert metrics["caption"] == "Now" and 0 < len(metrics["items"]) <= 4


@pytest.mark.database
def test_a_reader_without_the_dataset_gets_a_reason_not_the_rows(app):
    """A reader whose role lacks the dataset: the block says so instead of failing the file.

    Every seeded persona can read every dataset, so the role is narrowed here —
    the shape of a custom role an administrator made without records access.
    """
    from dataclasses import replace

    from src.core.data.db import session_scope
    from src.services.records.explorer import resources

    viewer = principal(app, "user")
    needed = resources()["order"].permission
    reader = replace(viewer, permissions=frozenset(p for p in viewer.permissions if p != needed))
    with session_scope() as session:
        out = docs.resolve(session, SimpleNamespace(blocks=[
            {"id": "t", "kind": "TABLE", "entity": "order"},
            {"id": "m", "kind": "METRICS", "entity": "order"},
            {"id": "c", "kind": "CHART", "entity": "order", "dimension": "status"},
        ]), principal=reader, images={}, orientation="landscape")
        session.rollback()
    assert [piece["kind"] for piece in out] == ["NOTE", "NOTE", "NOTE"]
    assert all(piece["text"].startswith("[") for piece in out)


@pytest.mark.database
def test_the_api_refuses_what_it_cannot_render(client, monkeypatch):
    headers = as_each(monkeypatch)
    admin = headers("admin")
    bad = [
        {"name": "  "},
        {"name": "x", "page": "A4"},
        {"name": "x", "blocks": "all of them"},
        {"name": "x", "blocks": [{"kind": "TEXT"}] * (docs.MAX_BLOCKS + 1)},
        {"name": "x", "blocks": ["text"]},
        {"name": "x", "blocks": [{"kind": "VIDEO"}]},
        {"name": "x", "blocks": [{"kind": "CHART", "filters": []}]},
        {"name": "x", "blocks": [{"kind": "TABLE", "filters": "x"}]},
        {"name": "x", "blocks": [{"kind": "METRICS", "filters": 1}]},
        {"name": "x", "blocks": [{"kind": "REPORT", "report_id": "not-a-uuid"}]},
    ]
    for body in bad:
        response = client.post(DOCUMENTS, json=body, headers=admin)
        assert response.status_code == 400, (body, response.get_json())
    assert client.post(DOCUMENTS, data="[]", headers={**admin, "Content-Type": "application/json"}).status_code == 400
