# `src/pages/ChartBuilderPage` — ChartBuilderPage

`/charts/builder` — pick the picture first, and let it tell you what it needs (§28, §44).

## Files

| File | What it is |
| --- | --- |
| `builderHooks.ts` | The chart builder's smaller hooks: the preview's height, and what the palette can do here. |
| `index.tsx` | `/charts/builder` — pick the picture first, and let it tell you what it needs (§28, §44). |
| `useChartBuilderPage.ts` | What the page reads, what it keeps in the address, and what it derives. |

## Folders

- [`src/pages/ChartBuilderPage/parts`](parts/docs.md) — Chart builder sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (ChartBuilderPage)`
- `builderHooks.ts` — `useChartHeight`, `useBuilderCommands`
- `useChartBuilderPage.ts` — `useChartBuilderPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components/analysis`](../../components/analysis/docs.md), [`src/components/charts`](../../components/charts/docs.md), [`src/components/feedback`](../../components/feedback/docs.md), [`src/entities`](../../entities/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
