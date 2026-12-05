# `src/pages/ReportBuilderPage` — ReportBuilderPage

`/reports/builder` — composing a *document*, not a chart (§28).

## Files

| File | What it is |
| --- | --- |
| `draftEditing.ts` | Editing the draft in memory: the page, and adding, changing, moving and removing blocks. |
| `index.tsx` | `/reports/builder` — composing a *document*, not a chart (§28). |
| `model.tsx` | The report builder's vocabulary: block kinds, paper, and how a block is described in the outline. |
| `useDocumentWrites.ts` | Every write the report builder makes: create, compose, save, copy, export. |
| `useReportBuilder.tsx` | What the page reads, what it keeps in the address, and what it derives. |

## Folders

- [`src/pages/ReportBuilderPage/parts`](parts/docs.md) — Report composer sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (ReportBuilderPage)`
- `draftEditing.ts` — `draftEditing`
- `model.tsx` — `describe`
- `useDocumentWrites.ts` — `useDocumentWrites`
- `useReportBuilder.tsx` — `useReportBuilder`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/documents`](../../components/documents/docs.md), [`src/lib`](../../lib/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
