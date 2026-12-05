# `src/components/records/BulkDialog` — BulkDialog

Confirming a change to many records, and reading what happened (§43, §75).

## Files

| File | What it is |
| --- | --- |
| `BulkParts.tsx` | The §75 half: how many, which, and what will be left alone. |
| `bulkWords.ts` | The fields a bulk edit offers: a closed vocabulary, and nothing else. |
| `index.tsx` | Confirming a change to many records, and reading what happened (§43, §75). |

## Entry points and exports

- `index.tsx` — the folder's import: `confirmLabel`, `settableFields`, `BulkDialog`
- `BulkParts.tsx` — `Consequences`, `Outcome`
- `bulkWords.ts` — `settableFields`, `confirmLabel`, `singular`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/records`](../docs.md).

Part of [`src/components/records`](../docs.md).
