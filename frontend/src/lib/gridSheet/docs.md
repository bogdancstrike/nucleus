# `src/lib/gridSheet` — gridSheet

The pure half of the bulk-edit grid (§18): reading a pasted block, turning a typed or pasted string into the value a column stores, writing a block back out, and the undo history. No React here, so every rule is a unit test away.

## Files

| File | What it is |
| --- | --- |
| `clipboard.ts` | Reading a pasted block, and writing one back out. |
| `columns.ts` | Column kinds, and turning a typed or pasted string into the value a column stores — and back. |
| `edits.ts` | Pending edits, the undo history, and what a save sends. |
| `index.ts` | The pure half of the bulk-edit grid (§18): reading a pasted block, turning a typed or pasted string into the value a column stores, writing a block back out, and the undo history. |
| `selection.ts` | The active cell, the selected range, and keeping both inside the sheet. |

## Entry points and exports

- `index.ts` — the folder's import: `* from ./columns`, `* from ./clipboard`, `* from ./selection`, `* from ./edits`
- `clipboard.ts` — `parseClipboard`, `toTSV`
- `columns.ts` — `parseNumber`, `parseDate`, `humanChoice`, `coerceCell`, `displayCell`
- `edits.ts` — `applyEdits`, `emptyHistory`, `record`, `undo`, `redo`, `savable`, `counts`
- `selection.ts` — `rangeOf`, `inRange`, `clamp`

## Neighbours

Uses: [`src/lib`](../docs.md).

Used by: [`src/components/recordsAnalytics/RecordGrid`](../../components/recordsAnalytics/RecordGrid/docs.md), [`src/pages/recordsAnalytics`](../../pages/recordsAnalytics/docs.md).

Part of [`src/lib`](../docs.md).
