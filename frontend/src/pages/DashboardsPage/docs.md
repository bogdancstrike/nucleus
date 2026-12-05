# `src/pages/DashboardsPage` — DashboardsPage

`/dashboards` — the reader's own dashboards, and the ones shared with them (§45, §67).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/dashboards` — the reader's own dashboards, and the ones shared with them (§45, §67). |
| `useDashboardsPage.tsx` | What the page reads, what it keeps in the address, and what it derives. |
| `useDashboardWrites.ts` | Every write the dashboards page makes: the board, its widgets, its layout, a copy. |
| `widgetMoves.ts` | The keyboard and menu moves on a dashboard's widgets, written as whole layouts. |

## Folders

- [`src/pages/DashboardsPage/parts`](parts/docs.md) — My dashboards sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (DashboardsPage)`
- `useDashboardsPage.tsx` — `useDashboardsPage`
- `useDashboardWrites.ts` — `useDashboardWrites`
- `widgetMoves.ts` — `widgetMoves`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/dashboards`](../../components/dashboards/docs.md), [`src/components/dashboards/grid`](../../components/dashboards/grid/docs.md), [`src/components/feedback`](../../components/feedback/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
