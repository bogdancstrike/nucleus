"""Report documents: report documents files."""

from __future__ import annotations

from src.core.files import documents


def test_a_pdf_is_produced_from_resolved_content():
    body = documents.render_pdf(
        title="Quarterly review",
        page={"size": "A4", "orientation": "portrait", "margin_mm": 20,
              "header": "Acme", "footer": "Confidential", "page_numbers": True,
              "cover": True, "subtitle": "Q3", "accent": "#5b5bd6"},
        blocks=[
            {"kind": "HEADING", "text": "Summary", "level": 2},
            {"kind": "TEXT", "text": "Two paragraphs.\n\nThe second one."},
            {"kind": "METRICS", "caption": "Orders",
             "items": [{"label": "Revenue", "value": "1,204"}]},
            {"kind": "TABLE", "caption": "By channel", "columns": ["Channel", "Total"],
             "rows": [["Web", "900"], ["Phone", "304"]], "note": ""},
            {"kind": "PAGE_BREAK"},
            {"kind": "NOTE", "text": "[a report that was deleted]"},
        ],
    )
    assert body.startswith(b"%PDF")
    assert len(body) > 1500


def test_an_ampersand_does_not_end_the_build():
    """ReportLab parses paragraph text as XML; `Smith & Sons` is a real name."""
    body = documents.render_pdf(
        title="Smith & Sons <Ltd>",
        page={"cover": True},
        blocks=[{"kind": "TEXT", "text": "Sales to Smith & Sons rose <sharply>."}],
    )
    assert body.startswith(b"%PDF")


def test_a_docx_is_a_zip_of_xml():
    body = documents.render_docx(
        title="Quarterly review",
        page={"size": "A4", "orientation": "landscape", "margin_mm": 15,
              "header": "Acme", "footer": "", "page_numbers": True, "cover": False},
        blocks=[
            {"kind": "HEADING", "text": "Summary", "level": 1},
            {"kind": "TABLE", "columns": ["Channel"], "rows": [["Web"]], "caption": "c"},
        ],
    )
    assert body[:2] == b"PK"


def test_a_table_too_wide_drops_columns_rather_than_shrinking_type():
    """Six-point text is not a smaller table, it is an unreadable one."""
    columns = [f"c{index}" for index in range(10)]
    rows = [[str(index) for index in range(10)]]
    fitted, cut, dropped = documents.fit_columns(columns, rows, "portrait")
    assert len(fitted) == 6
    assert len(cut[0]) == 6
    assert dropped == 4
    # Landscape has room for more, which is the whole reason it is an option.
    assert documents.fit_columns(columns, rows, "landscape")[2] == 1


def test_an_image_that_did_not_arrive_is_none_rather_than_an_exception():
    """A chart the browser could not capture is a table, not a failed export."""
    assert documents.decode_png(None) is None
    assert documents.decode_png("not a data url") is None
    assert documents.decode_png("data:image/png;base64,!!!") is None
    assert documents.decode_png(
        "data:image/png;base64,iVBORw0KGgo="
    ) == b"\x89PNG\r\n\x1a\n"


def test_a_file_name_survives_being_downloaded():
    assert documents.filename("Q3 / Review: final", "pdf") == "q3-review-final.pdf"
    assert documents.filename("", "docx") == "document.docx"
