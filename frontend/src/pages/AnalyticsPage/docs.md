# `src/pages/AnalyticsPage` — AnalyticsPage

`/analytics` — one question asked of any dataset (§2, §44, §53, §71).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/analytics` — one question asked of any dataset (§2, §44, §53, §71). |
| `model.tsx` | The analytics page's helpers: the breakdown kinds, the analysis query, and how its numbers and labels read. |
| `useAnalyticsPage.tsx` | What the page reads, what it keeps in the address, and what it derives. |

## Folders

- [`src/pages/AnalyticsPage/parts`](parts/docs.md) — Analytics page sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (AnalyticsPage)`
- `model.tsx` — `BREAKDOWN_KINDS`, `useAnalysis`, `primaryKey`, `secondDimension`, `labelOf`, `periodLabel`, `formatMeasure`, `capitalise`
- `useAnalyticsPage.tsx` — `useAnalyticsPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/entities`](../../entities/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
