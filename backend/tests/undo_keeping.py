"""Keeping the before-image of rows a statement is about to change, and of the rows it cascades to."""

from __future__ import annotations

import json


class KeptRows:
    """The half of `UndoLog` that remembers rows before they change.

    Expects `current` (the open window) and `metadata` (the schema) on the
    instance; `UndoLog` provides both.
    """

    def _keep(self, table, rows: list[str]) -> None:
        window = self.current
        names = [c.name for c in table.primary_key.columns]
        for text in rows:
            row = json.loads(text)
            entry = (table.name, tuple(str(row.get(n)) for n in names))
            if entry in window.inserted or entry in window.original:
                continue
            window.original[entry] = text

    def _keep_dependants(self, reader, table, rows: list[str], depth: int = 0) -> None:
        """The rows a foreign key will cascade to or null when these go."""
        if not rows or depth > 4:
            return
        parsed = [json.loads(text) for text in rows]
        for child in self.metadata.tables.values():
            for fk in child.foreign_key_constraints:
                if fk.referred_table is not table or (fk.ondelete or "").upper() not in ("CASCADE", "SET NULL"):
                    continue
                if len(fk.columns) != 1:
                    continue
                column = next(iter(fk.columns)).name
                referred = fk.elements[0].column.name
                values = sorted({str(r[referred]) for r in parsed if r.get(referred) is not None})
                if not values:
                    continue
                reader.execute(
                    f'SELECT row_to_json("{child.name}".*)::text FROM "{child.name}" '
                    f'WHERE "{column}"::text = ANY(%(v)s)',
                    {"v": values},
                )
                found = [r[0] for r in reader.fetchall()]
                self._keep(child, found)
                if (fk.ondelete or "").upper() == "CASCADE" and child is not table:
                    self._keep_dependants(reader, child, found, depth + 1)
