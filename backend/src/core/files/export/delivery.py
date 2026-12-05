"""Writing an export file, its HTTP response, and streaming rows."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Any, BinaryIO

from src.core.files.export.cells import Column, filename
from src.core.files.export.writers import csv_lines, json_lines, xlsx_bytes


def write_to(target: BinaryIO, rows: Iterable[Any], columns: list[Column], *, fmt: str) -> int:
    """Write the whole file into `target` and return how many rows it holds.

    The streamed `response` is for a download somebody is waiting on; this is
    for a background export (§30), which has to have the finished bytes before
    it can hand them to object storage. It takes a file object rather than
    returning bytes for the reason the streaming exists at all: a hundred
    thousand rows should cost a buffer, not a copy of the table. Give it a
    `SpooledTemporaryFile` and memory stays bounded whatever the row count.

    XLSX is still assembled in one piece, because a zip container cannot be
    written incrementally — which is why its ceiling is lower.
    """
    counted = 0

    def counting() -> Iterator[Any]:
        nonlocal counted
        for row in rows:
            counted += 1
            yield row

    if fmt == "xlsx":
        target.write(xlsx_bytes(counting(), columns))
        return counted

    lines = json_lines(counting(), columns) if fmt == "json" else csv_lines(counting(), columns)
    for chunk in lines:
        target.write(chunk.encode("utf-8"))
    return counted


CONTENT_TYPES = {
    "csv": "text/csv; charset=utf-8",
    "json": "application/json; charset=utf-8",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def response(rows: Iterable[Any], columns: list[Column], *, fmt: str, stem: str):
    """The download itself.

    `rows` is expected to be a generator that owns its own database session:
    this returns before a single row has been read, and a session opened by the
    handler would be closed by then. See `stream_rows`.
    """
    from flask import Response

    name = filename(stem, fmt)
    headers = {
        "Content-Disposition": f'attachment; filename="{name}"',
        # Proxies that buffer a streamed response defeat the point of
        # streaming it, and nginx is configured not to for exactly this.
        "X-Accel-Buffering": "no",
        "Cache-Control": "no-store",
    }

    if fmt == "xlsx":
        return Response(xlsx_bytes(rows, columns), mimetype=CONTENT_TYPES[fmt], headers=headers)

    body = json_lines(rows, columns) if fmt == "json" else csv_lines(rows, columns)
    return Response(body, mimetype=CONTENT_TYPES[fmt], headers=headers)
