# `src/pages/ComparePage` — ComparePage

Two or more records side by side, with the differences marked (§47).

## Files

| File | What it is |
| --- | --- |
| `columns.tsx` | A column for the field names, then one per record — each cell its value, marked where the records disagree. |
| `compare.ts` | What the reader is looking at, in one sentence. |
| `index.tsx` | Two or more records side by side, with the differences marked (§47). |

## Entry points and exports

- `index.tsx` — the folder's import: `idsFrom`, `summarise`, `default (ComparePage)`
- `columns.tsx` — `compareColumns`
- `compare.ts` — `summarise`, `idsFrom`, `readable`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
