"""Executing an import: writing every valid row."""

from __future__ import annotations

from typing import Any

from src.core import vocabulary
from src.core.runtime import background
from src.core.http.errors import ConflictError
from src.models.platform import ImportRun
from src.services.transfer.imports.run_view import (
    _serialise,
    _unmapped_required,
    can_execute,
)
from src.services.transfer.imports.runs import _row_for
from src.services.transfer.imports.targets import PERMISSION
from src.services.transfer.imports.import_run import run


def execute(session, ident: Any, *, principal) -> dict[str, Any]:
    """Write the valid rows. All of them or none of them.

    Off the request, as an export is (§30): five thousand inserts and their
    audit entries are not a request a browser holds open. The row goes RUNNING
    immediately and the page follows it, which is honest — and a small import
    is finished before the page has redrawn.
    """
    principal.require(PERMISSION)
    row = _row_for(session, ident, principal=principal)

    if not can_execute(row):
        raise ConflictError(
            _why_not(row),
            details={
                "status": row.status,
                "valid_rows": row.valid_rows,
                "unmapped_required": _unmapped_required(row),
            },
        )

    row.status = "RUNNING"
    row.step = "EXECUTE"
    session.commit()

    run_id = row.id
    # The principal is captured, not looked up again: the records are created
    # *as* the person who asked, and their permissions were checked here.
    mechanism = background.spawn(
        lambda: run(run_id, principal), name=f"import:{row.reference}"
    )
    session.refresh(row)
    return {**_serialise(row, detail=True), "ran_as": mechanism}


def _why_not(row: ImportRun) -> str:
    """Why this import cannot be run, in the words the page shows."""
    if row.status == "COMPLETED":
        return f"{row.reference} has already been imported."
    if row.status == "RUNNING":
        return f"{row.reference} is being imported now."
    if row.status not in vocabulary.IMPORT_OPEN:
        return f"{row.reference} was {row.status.lower()} and cannot be run."
    missing = _unmapped_required(row)
    if missing:
        return (
            "Every required field needs a column before this can run: "
            + ", ".join(missing)
            + "."
        )
    if row.valid_rows <= 0:
        return "No row in this file is valid, so there is nothing to import."
    return f"{row.reference} has not been validated yet."
