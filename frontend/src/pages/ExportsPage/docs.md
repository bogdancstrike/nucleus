# `src/pages/ExportsPage` — ExportsPage

`/exports` — the exports you asked for, and the files they became (§30).

## Files

| File | What it is |
| --- | --- |
| `exportColumns.tsx` | What a row is and where it stands — the columns that act on nothing. |
| `exportCopy.ts` | How often to look again while something is still being produced. |
| `ExportDetail.tsx` | One export, in full. |
| `index.tsx` | `/exports` — the exports you asked for, and the files they became (§30). |
| `NewExportDrawer.tsx` | Ask for an export: a dataset and a format, with the count answered before anything is queued. |
| `useExportMutations.ts` | Queue the composed export, ask for one again, discard one, or fetch its file. |
| `useExportsPage.ts` | The exports, the open one and the filter in the address, the new-export choices, and what is done to a row. |

## Entry points and exports

- `index.tsx` — the folder's import: `advice`, `situation`, `tone`, `default (ExportsPage)`
- `exportColumns.tsx` — `exportColumns`, `exportCard`
- `exportCopy.ts` — `WHILE_WORKING_MS`, `situation`, `tone`, `working`, `advice`, `STATUS_LABELS`, `summary`, `countLabel`
- `ExportDetail.tsx` — `ExportDetail`
- `NewExportDrawer.tsx` — `NewExportDrawer`
- `useExportMutations.ts` — `useExportMutations`
- `useExportsPage.ts` — `useExportsPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/listing`](../../components/listing/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
