"""Small Word XML pieces: escaping, captions, the page-number field."""

from __future__ import annotations

from typing import Any


def _escape(value: Any) -> str:
    """Text as ReportLab's mini-markup will read it.

    Paragraph parses a subset of XML, so a customer called `Smith & Sons` ends
    a build with a parse error rather than a document. Escaped here, once,
    rather than trusted at thirty call sites.
    """
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _quiet(paragraph, colour, size) -> None:
    for run in paragraph.runs:
        run.font.size = size
        run.font.color.rgb = colour


def _caption(document, text: str) -> None:
    from docx.shared import Pt, RGBColor

    paragraph = document.add_paragraph()
    run = paragraph.add_run(text)
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)


def _page_number_field(paragraph) -> None:
    """`PAGE` as a Word field, so the number is computed rather than typed."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    run = paragraph.add_run(" ")
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instruction)
    run._r.append(end)
