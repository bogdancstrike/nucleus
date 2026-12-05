"""Loading a spreadsheet somebody exported from something else (§29): imports record leaves seeded."""

from __future__ import annotations

from sqlalchemy import select

from src.core import vocabulary
from src.core.data.db import session_scope


def test_no_seeded_import_describes_a_file_that_could_not_exist():
    """The defects building this page found, asserted against the database.

    Every one of these was true of the seeded runs: `valid = total - invalid`
    beside a non-zero `skipped`, so three of four counts were mutually
    impossible; the same five column names whatever the target, four of them
    mapped onto fields `order` and `task` do not accept; up to 25,000 rows
    against a cap of 5,000; and open drafts holding nothing, so resuming one
    showed an empty wizard.

    Asked here rather than through the API because the API only ever shows a
    reader *their own* runs — which is right, and means only a query can see
    all of them.
    """
    from src.core.files import importer
    from src.models.platform import ImportRun
    from src.services.records import explorer

    creatable = {
        key for key, resource in explorer.resources().items() if resource.identity is not None
    }

    with session_scope() as session:
        rows = session.scalars(select(ImportRun)).all()
        assert rows, "run `make seed`; there are no import runs"

        wrong: list[str] = []
        for row in rows:
            if row.target_entity not in creatable:
                wrong.append(f"{row.reference}: imports into something that cannot be created")
                continue
            resource = explorer.resources()[row.target_entity]
            columns = {str(item.get("name")) for item in (row.detected_columns or [])}
            mapping = row.column_mapping or {}
            if set(mapping) - columns:
                wrong.append(f"{row.reference}: maps columns the file does not have")
            if set(mapping.values()) - set(resource.writable):
                wrong.append(f"{row.reference}: maps onto fields the target does not accept")
            if row.total_rows > importer.MAX_ROWS:
                wrong.append(f"{row.reference}: more rows than an import may carry")
            counted = row.valid_rows + row.invalid_rows + row.skipped_rows
            if (row.status in vocabulary.IMPORT_COUNTED or counted) and (
                counted != row.total_rows
            ):
                wrong.append(f"{row.reference}: its four counts do not add up")

    assert wrong == [], "run `make sync-imports`"


def test_every_open_seeded_run_can_actually_be_resumed():
    """A draft that holds no rows is a wizard that reopens empty.

    Which is what the whole flow exists to support, and what every seeded
    draft did before the repair.
    """
    from src.models.platform import ImportRun

    with session_scope() as session:
        rows = session.scalars(
            select(ImportRun).where(ImportRun.status.in_(("DRAFT", "VALIDATED")))
        ).all()
        empty = [row.reference for row in rows if not (row.staged_rows or [])]
        # And the total is the rows it holds: two independent numbers let a
        # draft claim four hundred and stage sixty.
        lying = [
            row.reference for row in rows if len(row.staged_rows or []) != row.total_rows
        ]

    assert empty == [], "run `make sync-imports`"
    assert lying == []


def test_a_finished_seeded_run_is_not_still_holding_the_file():
    from src.models.platform import ImportRun

    with session_scope() as session:
        rows = session.scalars(
            select(ImportRun).where(ImportRun.status.notin_(("DRAFT", "VALIDATED")))
        ).all()
        holding = [row.reference for row in rows if (row.staged_rows or [])]
    # A copy of somebody's spreadsheet, kept after the rows became records.
    assert holding == []
