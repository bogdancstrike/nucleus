# `src/pages/DashboardPage` — /dashboard — the organisation dashboard

The organisation dashboard: KPIs, charts, alerts and activity over a period (§2, §44); `useDashboardPage` reads and derives, `model.tsx` holds the vocabulary, `parts/` the sections.

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | Default export `DashboardPage`. |
| `model.tsx` | The organisation dashboard's vocabulary: icons, chart shapes, drill-downs, severities, and the width hook. |
| `useDashboardPage.tsx` | What the page reads, what it keeps in the address, and what it derives. |

## Folders

- [`src/pages/DashboardPage/parts`](parts/docs.md) — Organisation dashboard sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (DashboardPage)`
- `model.tsx` — `ICONS`, `SHAPES`, `DRILL_DOWN`, `SEVERITY`, `isEmptyPanel`, `useWidth`
- `useDashboardPage.tsx` — `useDashboardPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
