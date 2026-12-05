# `src/entities/EntityChrome` — EntityChrome

The parts every entity page keeps in common (§7).

## Files

| File | What it is |
| --- | --- |
| `EntityFilters.tsx` | Search plus one select per faceted field. |
| `EntityHeader.tsx` | Title, live count, export and the escape hatch to the Data Explorer. |
| `EntityStates.tsx` | Which of the four things a list with no rows should say (§34). |
| `EntityTools.tsx` | The right-hand side of a list's toolbar: refresh, saved views, clear, the wider question, the grid and the export — the same on every entity list. |
| `formatMetric.ts` | A declared metric as a number a person can read. |
| `index.ts` | The parts every entity page keeps in common (§7). |
| `MetricStrip.tsx` | The dataset's declared headline numbers, over the rows currently in view. |
| `QualityChip.tsx` | "3 data issues", beside the count, on every list (§65). |

## Entry points and exports

- `index.ts` — the folder's import: `EntityHeader`, `EntityFilters`, `MetricStrip`, `MetricStripPlaceholder`, `formatMetric`, `EntityEmpty`, `EntityError`
- `EntityFilters.tsx` — `EntityFilters`
- `EntityHeader.tsx` — `EntityHeader`
- `EntityStates.tsx` — `EntityEmpty`, `EntityError`
- `EntityTools.tsx` — `EntityTools`
- `formatMetric.ts` — `formatMetric`
- `MetricStrip.tsx` — `MetricStrip`, `MetricStripPlaceholder`
- `QualityChip.tsx` — `QualityChip`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../../components/docs.md), [`src/entities`](../docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/components/dashboards/widgets/bodies`](../../components/dashboards/widgets/bodies/docs.md), [`src/components/documents/previews`](../../components/documents/previews/docs.md), [`src/pages/AnalyticsPage/parts`](../../pages/AnalyticsPage/parts/docs.md), [`src/pages/entities/CustomersPage`](../../pages/entities/CustomersPage/docs.md), [`src/pages/entities/DevicesFleetPage`](../../pages/entities/DevicesFleetPage/docs.md), [`src/pages/entities/OrdersLedgerPage`](../../pages/entities/OrdersLedgerPage/docs.md), [`src/pages/entities/ProjectsPortfolioPage`](../../pages/entities/ProjectsPortfolioPage/docs.md), [`src/pages/entities/TasksBoardPage`](../../pages/entities/TasksBoardPage/docs.md), [`src/pages/entities/TicketsQueuePage`](../../pages/entities/TicketsQueuePage/docs.md), [`src/public/PublicDashboardPage`](../../public/PublicDashboardPage/docs.md).

Part of [`src/entities`](../docs.md).
