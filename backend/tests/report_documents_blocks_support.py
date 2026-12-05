"""Shared fixtures and helpers for the report documents blocks tests."""

from __future__ import annotations

import base64
import io

from tests.personas import PREFIX


DOCUMENTS = f"{PREFIX}/api/report-documents"


def _png(width: int = 40, height: int = 20) -> bytes:
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (width, height), (36, 87, 214)).save(buffer, format="PNG")
    return buffer.getvalue()


def _data_url(png: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(png).decode()


EVERY_PIECE = [
    {"kind": "HEADING", "text": "Quarter <in> review & more", "level": 1},
    {"kind": "HEADING", "text": "Detail", "level": 3},
    {"kind": "TEXT", "text": "First paragraph.\nSecond line.\n\nAnother paragraph.\n\n   "},
    {"kind": "NOTE", "text": "[You cannot see orders]"},
    {"kind": "DIVIDER"},
    {"kind": "SPACER", "size": "small"},
    {"kind": "SPACER", "size": "large"},
    {"kind": "PAGE_BREAK"},
    {"kind": "IMAGE", "png": None},
    {"kind": "METRICS", "caption": "Headline", "items": [{"label": "Open", "value": "12"},
                                                         {"label": "Late", "value": "3"}]},
    {"kind": "METRICS", "items": []},
    {"kind": "TABLE", "caption": "Rows", "columns": ["A", "B"], "rows": [["1", "2"], ["3", "4"]],
     "note": "2 more columns"},
    {"kind": "TABLE", "columns": []},
]


def _first_report_id(session) -> str | None:
    from sqlalchemy import select

    from src.models.personal import Report

    return session.scalar(select(Report.id).where(Report.deleted_at.is_(None), Report.scope == "PUBLIC").limit(1))
