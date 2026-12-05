"""Undo what a test did to the shared database — and only that.

How it works and why: docs/testing/backend.md ("undoes exactly what it did").
"""

from __future__ import annotations

from typing import Any

from tests.undo_keeping import KeptRows
from tests.undo_restore import recount_tags, restore, sweep
from tests.undo_sql import _bound_key, _same_database, _select_for


class Window:
    """What one test (or the time between tests) changed."""

    def __init__(self) -> None:
        #: (table, key as text) → (Table, key as bound) — rows we inserted.
        self.inserted: dict[tuple[str, tuple], tuple[Any, tuple]] = {}
        #: (table, key as text) → the row as JSON, the first time we saw it.
        self.original: dict[tuple[str, tuple], str] = {}
        #: Keys this window deleted: re-inserting one is a restore, not ours.
        self.deleted: set[tuple[str, tuple]] = set()

    def __bool__(self) -> bool:
        return bool(self.inserted or self.original)


class UndoLog(KeptRows):
    def __init__(self) -> None:
        #: Session totals, for the line the run ends with.
        self.swept = self.restored = 0
        self.leftovers: list[str] = []
        self.active = False
        self.url = None
        self.metadata = None
        self.outside = Window()
        self.current = self.outside

    # ── lifecycle ──────────────────────────────────────────────────────

    def begin_session(self, url, metadata) -> None:
        self.url, self.metadata, self.active = url, metadata, True

    def start(self) -> None:
        self.current = Window()

    def stop(self) -> Window:
        window, self.current = self.current, self.outside
        return window

    # ── recording ──────────────────────────────────────────────────────

    def before(self, conn, cursor, statement, parameters, context, executemany):  # noqa: ARG002
        """`before_cursor_execute`: keep the rows an UPDATE/DELETE will change."""
        if not self.active or not _same_database(conn.engine.url, self.url):
            return
        head = statement.lstrip()[:7].upper()
        if head.startswith("UPDATE"):
            kind = "UPDATE"
        elif head.startswith("DELETE"):
            kind = "DELETE"
        else:
            return
        query = _select_for(statement, kind)
        if query is None:
            return
        table_name, sql = query
        table = self.metadata.tables.get(table_name.strip('"'))
        if table is None or not table.primary_key.columns:
            return
        batches = parameters if executemany else [parameters]
        raw = conn.connection.dbapi_connection
        try:
            with raw.cursor() as reader:
                reader.execute("SAVEPOINT nx_undo")
                try:
                    for params in batches:
                        reader.execute(sql, params if params is not None else {})
                        rows = [r[0] for r in reader.fetchall()]
                        self._keep(table, rows)
                        if kind == "DELETE":
                            self._keep_dependants(reader, table, rows)
                    reader.execute("RELEASE SAVEPOINT nx_undo")
                except Exception:  # noqa: BLE001 - a capture never breaks the statement
                    reader.execute("ROLLBACK TO SAVEPOINT nx_undo")
        except Exception:  # noqa: BLE001 - e.g. no transaction block (autocommit)
            return

    def after(self, conn, cursor, statement, parameters, context, executemany):  # noqa: ARG002
        """`after_cursor_execute`: remember the keys a successful INSERT wrote."""
        if not self.active or context is None or getattr(context, "compiled", None) is None:
            return
        if not (context.isinsert or context.isdelete):
            return
        table = getattr(context.compiled.statement, "table", None)
        if table is None or not hasattr(table, "primary_key"):
            return
        if not _same_database(conn.engine.url, self.url):
            return
        window = self.current
        for params in context.compiled_parameters or ():
            bound = _bound_key(table, params)
            if bound is None:
                continue
            entry = (table.name, tuple(str(v) for v in bound))
            if context.isinsert:
                if entry not in window.deleted:
                    window.inserted[entry] = (table, bound)
            else:
                window.deleted.add(entry)
                window.inserted.pop(entry, None)

    # ── undoing ────────────────────────────────────────────────────────

    def undo(self, engine, window: Window) -> list[str]:
        """Delete what the window inserted, then put back what it changed.

        Recording is paused meanwhile: the undo's own statements are not part
        of anybody's window.
        """
        active, self.active = self.active, False
        try:
            refused = sweep(engine, window.inserted)
            written: list[int] = []
            if window.original:
                refused += restore(engine, window.original, self.metadata, written)
            recount_tags(engine)
            self.swept += len(window.inserted)
            self.restored += sum(written)
            self.leftovers += refused
        finally:
            self.active = active
        return refused


LOG = UndoLog()

