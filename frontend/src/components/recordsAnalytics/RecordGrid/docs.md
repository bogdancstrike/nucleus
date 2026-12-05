# `src/components/recordsAnalytics/RecordGrid` — RecordGrid

The bulk-edit grid (§18): a spreadsheet over a record list.

## Files

| File | What it is |
| --- | --- |
| `CellEditor.tsx` | The in-cell editor: a select for choices and yes/no, an input otherwise. |
| `index.tsx` | The bulk-edit grid (§18): a spreadsheet over a record list. |
| `layout.ts` | The grid's geometry and the row shape it edits. |
| `SheetRow.tsx` | One record's row: its heading, then a cell per column — selected, pending, invalid or just saved. |
| `useGridInput.ts` | The keyboard and the clipboard: arrows move, Shift selects, Tab and Enter move on, F2 or typing edits, Escape cancels, Delete clears, Ctrl+C/V copy and paste, Ctrl+D fills down, Ctrl+Z/Y undo and redo, Ctrl+S saves. |
| `useGridModel.ts` | The grid's model, apart from its view: the rows, the pending edits and their undo history, the selection, the cell being edited, and every operation on them — write, move, edit, undo, fill, clear, copy out. |
| `useGridSave.ts` | Saving: one change set per row through the records bulk API; applied cells flash, refused ones keep the server's reason. |

## Entry points and exports

- `index.tsx` — the folder's import: `RecordGrid`
- `CellEditor.tsx` — `CellEditor`
- `layout.ts` — `ROW`, `HEAD`, `OVERSCAN`, `ROWHEAD`, `widthOf`, `displayText`
- `SheetRow.tsx` — `SheetRow`
- `useGridInput.ts` — `useGridInput`
- `useGridModel.ts` — `useGridModel`
- `useGridSave.ts` — `useGridSave`

## Neighbours

Uses: [`src/api/recordsAnalytics`](../../../api/recordsAnalytics/docs.md), [`src/lib`](../../../lib/docs.md), [`src/lib/gridSheet`](../../../lib/gridSheet/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/pages/recordsAnalytics`](../../../pages/recordsAnalytics/docs.md).

Part of [`src/components/recordsAnalytics`](../docs.md).
