"""The reader's exports: the list and one export."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, select

from src.core import vocabulary
from src.core.http.errors import NotFoundError
from src.core.utils.pagination import envelope, parse_page, parse_uuid
from src.core.data.query import (
    Field,
    FieldSet,
    apply_filters,
    apply_sort,
    count_of,
    facets_for,
)
from src.models.platform import BackgroundJob
from src.services.transfer.exports.policy import KIND, PERMISSION, retention_days
from src.services.transfer.exports.export_rows import _serialise


def _fields() -> FieldSet:
    """What an export list can be filtered and sorted by.

    Deliberately short. This is somebody's own small list of recent requests,
    not a dataset — a facet panel over four rows is furniture, not a feature.
    """
    return FieldSet(
        Field("reference", BackgroundJob.reference, label="Reference", searchable=True),
        Field("name", BackgroundJob.name, label="Export", searchable=True),
        Field("status", BackgroundJob.status, kind="enum", label="Status", facet=True,
              choices=vocabulary.JOB_STATUS),
        Field("created_at", BackgroundJob.created_at, kind="datetime", label="Requested"),
        Field("finished_at", BackgroundJob.finished_at, kind="datetime", label="Finished"),
    )


def _mine(principal) -> Select:
    """This person's exports, and nobody else's. See the module note."""
    return select(BackgroundJob).where(
        BackgroundJob.kind == KIND,
        BackgroundJob.initiated_by_id == principal.user_id,
    )


def listing(session, args, *, principal) -> dict[str, Any]:
    """One page of my exports, newest first."""
    principal.require(PERMISSION)
    fields = _fields()
    page = parse_page(args, default_sort="created_at")

    statement = apply_filters(_mine(principal), args, fields)
    total = count_of(session, statement)
    facets = facets_for(session, statement, fields)
    statement = apply_sort(statement, page, fields, default="created_at")
    rows = session.scalars(statement.offset(page.offset).limit(page.page_size)).all()

    days = retention_days(session)
    return envelope(
        [_serialise(row, days=days) for row in rows],
        total,
        page,
        facets=facets,
        fields=fields.describe(),
        columns=["reference", "name", "status", "rows", "created_at"],
    )


def _row_for(session, ident: Any, *, principal) -> BackgroundJob:
    """One of my exports, or a 404 that does not say whose it was.

    A "that belongs to somebody else" message is a way to confirm a reference
    exists, so an export that is not mine is one that is not there.
    """
    row = session.get(BackgroundJob, parse_uuid(ident, field="export id"))
    if row is None or row.kind != KIND or row.initiated_by_id != principal.user_id:
        raise NotFoundError("That export does not exist.", details={"id": str(ident)})
    return row


def entry(session, ident: Any, *, principal) -> dict[str, Any]:
    """One export, with its log lines."""
    principal.require(PERMISSION)
    return _serialise(_row_for(session, ident, principal=principal), days=retention_days(session))
