"""Undoing a window: deleting what was inserted, restoring what was changed, recounting tag caches."""

from __future__ import annotations

from typing import Any


def sweep(engine, inserted: dict) -> list[str]:
    """Delete the recorded rows, children before parents; return what refused.

    The order is derived rather than declared: newest table first, and a table
    whose delete is refused by a foreign key (a child of ours not yet gone) is
    retried after the others, until a pass makes no progress.
    """
    from sqlalchemy import tuple_
    from sqlalchemy.exc import DBAPIError

    by_table: dict[str, tuple[Any, list[tuple]]] = {}
    for (name, _text), (table, bound) in inserted.items():
        by_table.setdefault(name, (table, []))[1].append(bound)
        by_table[name] = by_table.pop(name)  # most recently written first
    pending = list(reversed(by_table))
    errors: dict[str, str] = {}
    while pending:
        refused = []
        for name in pending:
            table, keys = by_table[name]
            columns = list(table.primary_key.columns)
            try:
                with engine.begin() as connection:
                    for start in range(0, len(keys), 500):
                        chunk = keys[start:start + 500]
                        if len(columns) == 1:
                            condition = columns[0].in_([key[0] for key in chunk])
                        else:
                            condition = tuple_(*columns).in_(chunk)
                        connection.execute(table.delete().where(condition))
            except DBAPIError as exc:
                # A test's own temporary table (`tests/test_query` probes the
                # operators on one) is gone by teardown, and so are its rows.
                if getattr(getattr(exc, "orig", None), "pgcode", None) == "42P01":
                    continue
                refused.append(name)
                errors[name] = str(getattr(exc, "orig", exc)).strip().splitlines()[0]
        if len(refused) == len(pending):
            return [f"{name}: {errors[name]}" for name in refused]
        pending = refused
    return []


_COLUMNS: dict[str, list[str]] = {}


def _writable_columns(connection, table: str) -> list[str]:
    """The live table's columns, minus generated ones — the model may be ahead."""
    if table not in _COLUMNS:
        from sqlalchemy import text

        _COLUMNS[table] = list(connection.execute(text(
            "SELECT column_name FROM information_schema.columns WHERE table_schema = 'public' "
            "AND table_name = :t AND is_generated = 'NEVER' AND identity_generation IS NULL "
            "ORDER BY ordinal_position"), {"t": table}).scalars())
    return _COLUMNS[table]


def restore(engine, original: dict, metadata, counter: list | None = None) -> list[str]:
    """Put every kept row back as it was: update it, or insert it if it is gone.

    `counter`, when given, receives the number of rows actually written.
    """
    from sqlalchemy import text
    from sqlalchemy.exc import DBAPIError

    changed = 0
    pending = list(original.items())
    errors: dict[tuple, str] = {}
    while pending:
        failed = []
        for (name, key), row in pending:
            table = metadata.tables[name]
            names = [c.name for c in table.primary_key.columns]
            try:
                with engine.begin() as connection:
                    columns = _writable_columns(connection, name)
                    if not columns:
                        continue
                    cols = ", ".join(f'"{c}"' for c in columns)
                    match = " AND ".join(f'"{n}"::text = :k{i}' for i, n in enumerate(names))
                    params = {"row": row, **{f"k{i}": v for i, v in enumerate(key)}}
                    source = f"SELECT {cols} FROM json_populate_record(NULL::\"{name}\", CAST(:row AS json))"
                    # Only rows that differ are written: a statement the
                    # test rolled back left nothing to undo.
                    differs = f'row_to_json("{name}".*)::jsonb IS DISTINCT FROM CAST(:row AS jsonb)'
                    updated = connection.execute(
                        text(f'UPDATE "{name}" SET ({cols}) = ({source}) WHERE {match} AND {differs}'
                             if len(columns) > 1 else
                             f'UPDATE "{name}" SET {cols} = ({source}) WHERE {match} AND {differs}'),
                        params,
                    ).rowcount
                    if not updated:
                        updated = connection.execute(
                            text(f'INSERT INTO "{name}" ({cols}) {source} ON CONFLICT DO NOTHING'), params
                        ).rowcount
                    changed += updated
            except DBAPIError as exc:
                failed.append(((name, key), row))
                errors[(name, key)] = str(getattr(exc, "orig", exc)).strip().splitlines()[0]
        if len(failed) == len(pending):
            if counter is not None:
                counter.append(changed)
            return [f"restore {name} {key}: {errors[(name, key)]}" for (name, key), _row in failed]
        pending = failed
    if counter is not None:
        counter.append(changed)
    return []


def recount_tags(engine) -> None:
    """Recompute the derived counts the sweep may have invalidated.

    Deleting a link is not the whole undo when something else caches a count
    of it: a test that tags a seeded record leaves `tags.usage_count`
    incremented on a row seeded months ago. Recomputed rather than
    decremented, the same way the service does — a derived column has one
    truth, and it is the links.
    """
    from sqlalchemy import text

    with engine.begin() as connection:
        connection.execute(
            text(
                'UPDATE "tags" SET usage_count = ('
                '  SELECT count(*) FROM "tag_links" WHERE "tag_links".tag_id = "tags".id'
                ') WHERE usage_count <> ('
                '  SELECT count(*) FROM "tag_links" WHERE "tag_links".tag_id = "tags".id'
                ')'
            )
        )
