# `src/components/dashboards/grid` — Dashboard grid arithmetic

Pure layout rules for the widget grid: closing gaps and packing rows, and each kind's starting and smallest size.

## Files

| File | What it is |
| --- | --- |
| `arrange.ts` | Rearranging a dashboard's grid: closing the gaps, and packing the rows. |
| `sizes.ts` | How big a widget may be: the grid's row height, each kind's starting and smallest size, and the one-press presets. |

## Entry points and exports

- `arrange.ts` — `compacted`, `autoArranged`
- `sizes.ts` — `ROW_HEIGHT`, `GUTTER`, `PREVIEW_SIZES`, `MINIMUMS`, `MINIMUM`, `MAX_ROWS`, `SIZE_PRESETS`, `minimumFor`

## Neighbours

Uses: [`src/api`](../../../api/docs.md).

Used by: [`src/components/dashboards`](../docs.md), [`src/components/dashboards/widgets/modal`](../widgets/modal/docs.md), [`src/pages/DashboardsPage`](../../../pages/DashboardsPage/docs.md), [`src/pages/DashboardsPage/parts`](../../../pages/DashboardsPage/parts/docs.md).

Part of [`src/components/dashboards`](../docs.md).
