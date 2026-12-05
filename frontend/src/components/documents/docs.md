# `src/components/documents` — Report documents

Composed report documents (§28): what each block is and how it looks on paper; `previews/` draws each block kind from live data.

## Files

| File | What it is |
| --- | --- |
| `blocks.tsx` | What each block of a report document *is*, in one place (§28). |
| `DocumentBlocks.tsx` | What each block of a report document is, and what it looks like on paper (§28). |

## Folders

- [`src/components/documents/previews`](previews/docs.md) — Report document block previews

## Entry points and exports

- `blocks.tsx` — `BLOCK_SPECS`, `BLOCK_ORDER`, `newBlock`
- `DocumentBlocks.tsx` — `BlockPreview`

## Neighbours

Uses: [`src/api`](../../api/docs.md).

Used by: [`src/components/docs/BlockView`](../docs/BlockView/docs.md), [`src/pages/ReportBuilderPage`](../../pages/ReportBuilderPage/docs.md), [`src/pages/ReportBuilderPage/parts`](../../pages/ReportBuilderPage/parts/docs.md).

Part of [`src/components`](../docs.md).
