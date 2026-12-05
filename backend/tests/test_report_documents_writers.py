"""What each report-document block turns into, and what the files look like: report documents writers."""

from __future__ import annotations

import io
import zipfile

import pytest

from src.core.files import documents
from src.services.analytics import report_documents as docs
from tests.report_documents_blocks_support import EVERY_PIECE, _data_url, _png  # noqa: F401


@pytest.mark.parametrize("page", [
    {"size": "A4", "orientation": "portrait", "margin_mm": 20, "header": "Confidential",
     "footer": "Nucleus", "page_numbers": True, "cover": True, "subtitle": "Q3", "accent": "#2457D6"},
    {"size": "LETTER", "orientation": "landscape", "margin_mm": 12, "header": "", "footer": "",
     "page_numbers": False, "cover": False, "subtitle": "", "accent": "#000000"},
    {"size": "A4", "orientation": "portrait", "margin_mm": 20, "header": "", "footer": "",
     "page_numbers": True, "cover": True, "subtitle": "", "accent": "#2457D6"},
])
def test_both_writers_draw_every_kind_of_piece(page):
    blocks = [*EVERY_PIECE, {"kind": "IMAGE", "png": _png(), "caption": "A chart"},
              {"kind": "IMAGE", "png": _png(10, 10)}]

    pdf = documents.render_pdf(title="Quarterly <review>", page=page, blocks=blocks)
    assert pdf.startswith(b"%PDF") and len(pdf) > 1500

    docx = documents.render_docx(title="Quarterly review", page=page, blocks=blocks)
    with zipfile.ZipFile(io.BytesIO(docx)) as archive:
        xml = archive.read("word/document.xml").decode()
        assert len([n for n in archive.namelist() if n.startswith("word/media/")]) == 2
    assert "Quarter &lt;in&gt; review &amp; more" in xml and "Headline" in xml
    assert ("Quarterly review" in xml) == page["cover"]


def test_an_empty_document_still_makes_a_file():
    page = {**docs.DEFAULT_PAGE}
    assert documents.render_pdf(title="Empty", page={**page, "cover": False}, blocks=[]).startswith(b"%PDF")
    assert documents.render_docx(title="Empty", page=page, blocks=[])[:2] == b"PK"


def test_only_a_png_or_jpeg_data_url_is_a_picture():
    png = _png()
    assert documents.decode_png(_data_url(png)) == png
    assert documents.decode_png("data:image/png;base64,@@not base64@@") is None
    assert documents.decode_png("data:image/gif;base64,R0lGOD") is None
    assert documents.decode_png(None) is None and documents.decode_png(42) is None
    assert documents.filename("  Q3 / board review!  ", "pdf") == "q3-board-review.pdf"
    assert documents.filename("???", "docx") == "document.docx"
    columns, rows, dropped = documents.fit_columns(list("ABCDEFGH"), [list("12345678")], "portrait")
    assert columns == list("ABCDEF") and rows == [list("123456")] and dropped == 2
    assert documents.fit_columns(list("ABCDEFGH"), [list("12345678")], "landscape")[2] == 0


def test_numbers_and_cells_are_written_the_way_their_format_says():
    assert docs._metric({"value": 12.5, "format": "percent"}) == "12.5%"
    assert docs._metric({"value": 1234567, "format": "currency"}) == "1,234,567"
    assert docs._metric({"value": 2.25, "format": "hours"}) == "2.2"
    assert docs._metric({"value": 3, "format": "number"}) == "3"
    assert docs._metric({"value": 3.14159}) == "3.14"
    assert docs._metric({"value": "n/a"}) == "n/a"
    assert docs._number(None) == "" and docs._number("x") == "x" and docs._number(2.5) == "2.50"
    assert docs._cell(None) == "" and docs._cell(True) == "yes" and docs._cell(False) == "no"
    assert docs._cell(["a", "b"]) == "a, b" and docs._cell({"k": 1}) == "…" and docs._cell(7) == "7"
    assert docs._why("chart", ValueError("")) == "[this chart could not be read]"
    assert docs._measure_of({"aggregation": "sum", "measure": "amount"}) == {"aggregation": "sum", "field": "amount"}
    assert docs._measure_of({"aggregation": "sum"}) == {"aggregation": "count"}


def test_the_paper_is_clamped_not_refused():
    page = docs._page({"size": "tabloid", "orientation": "sideways", "margin_mm": "lots",
                       "accent": "blue", "header": "h" * 300, "page_numbers": 0, "cover": False})
    assert page["size"] == "A4" and page["orientation"] == "portrait"
    assert page["margin_mm"] == docs.DEFAULT_PAGE["margin_mm"]
    assert page["accent"] == docs.DEFAULT_PAGE["accent"] and len(page["header"]) == 160
    assert page["page_numbers"] is False and page["cover"] is False
    assert docs._page({"margin_mm": 400})["margin_mm"] == 50.0
    assert docs._page({"margin_mm": 1, "size": "letter", "orientation": "LANDSCAPE"}) | {} == {
        **docs._page({"margin_mm": 1, "size": "letter", "orientation": "LANDSCAPE"})}
    assert docs._page(None)["size"] == "A4"
