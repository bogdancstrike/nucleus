"""Seed checks for import runs: every run describable, every row accounted for."""

from __future__ import annotations

from sqlalchemy import select

from src.models.platform import ImportRun
from src.services.records.explorer import resources as _resources


def check_imports(session, problems: list[str], _orphans) -> None:
    # An import run must describe a file that could exist. Every one of these
    # was false on this installation before `/import` was built: the counts
    # did not add up, the mapping named fields the target does not have, the
    # row count was past what one import may carry, and an open draft held no
    # staged rows — so resuming one showed an empty wizard (§29).
    from src.core.files import importer as _importer
    from src.core import vocabulary

    for row in session.scalars(select(ImportRun)):
        resource = _resources().get(row.target_entity)
        if resource is None:
            problems.append(
                f"{row.reference}: imports into {row.target_entity}, which is not a dataset"
            )
            continue
        if resource.identity is None:
            problems.append(
                f"{row.reference}: imports into {row.target_entity}, which cannot be created"
            )

        columns = {str(item.get("name")) for item in (row.detected_columns or [])}
        mapping = row.column_mapping or {}
        stray_columns = sorted(set(mapping) - columns)
        if stray_columns:
            problems.append(
                f"{row.reference}: maps columns the file does not have: {stray_columns}"
            )
        stray_fields = sorted(set(mapping.values()) - set(resource.writable))
        if stray_fields:
            problems.append(
                f"{row.reference}: maps onto fields {row.target_entity} does not accept: "
                f"{stray_fields}"
            )
        if row.total_rows > _importer.MAX_ROWS:
            problems.append(
                f"{row.reference}: {row.total_rows} rows, past the {_importer.MAX_ROWS} an "
                "import may carry"
            )
        # Only once the rows have been checked — `IMPORT_COUNTED` names those
        # states. A DRAFT has been read and not yet validated, and a CANCELLED
        # run may have been abandoned from either side of that line.
        counted = row.valid_rows + row.invalid_rows + row.skipped_rows
        if (row.status in vocabulary.IMPORT_COUNTED or counted) and (
            counted != row.total_rows
        ):
            problems.append(
                f"{row.reference}: {row.valid_rows} valid + {row.invalid_rows} invalid + "
                f"{row.skipped_rows} skipped is not {row.total_rows} rows"
            )
        if row.imported_rows > row.valid_rows:
            problems.append(
                f"{row.reference}: imported {row.imported_rows} of {row.valid_rows} valid rows"
            )
        if row.status == "COMPLETED" and row.imported_rows != row.valid_rows:
            problems.append(
                f"{row.reference}: completed without importing every valid row"
            )
        if row.status in ("DRAFT", "VALIDATED"):
            staged = len(row.staged_rows or [])
            if not staged:
                problems.append(
                    f"{row.reference}: is open and holds no rows, so it cannot be resumed"
                )
            elif staged != row.total_rows:
                # An open run's total is the rows it holds. Two independent
                # numbers let a draft claim 400 rows and stage 60.
                problems.append(
                    f"{row.reference}: holds {staged} rows and claims {row.total_rows}"
                )
        if row.status == "VALIDATED" and row.valid_rows <= 0:
            # "Validated" has to mean there is something to import, or the
            # wizard offers an execute it will refuse (§76).
            problems.append(
                f"{row.reference}: is validated with no valid row in it"
            )
        if row.status not in ("DRAFT", "VALIDATED") and (row.staged_rows or []):
            problems.append(
                f"{row.reference}: has finished and still holds a copy of the file"
            )
        lines = set()
        for problem in row.errors or []:
            if "line" not in problem:
                problems.append(f"{row.reference}: an error with no line number")
                break
            lines.add(problem["line"])
        if len(lines) > max(row.invalid_rows, 0):
            # `invalid_rows` counts *lines*, so the report cannot name more of
            # them than the count admits to. It did: a repair rebuilt the
            # counts and left twelve problems describing seven bad rows.
            problems.append(
                f"{row.reference}: reports problems on {len(lines)} lines and counts "
                f"{row.invalid_rows} invalid"
            )
