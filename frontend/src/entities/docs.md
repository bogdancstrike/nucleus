# `src/entities` — Entity pages' shared layer

What every entity page (tasks, tickets, customers, orders, projects, devices) shares: the data layer (`useEntityView`), saved views, drill-down and analysis state in the URL, SLA and delivery rules; `list/`, `detail/` and `EntityChrome/` hold the shared views.

## Files

| File | What it is |
| --- | --- |
| `analysisDraft.ts` | The question an analysis screen is composing, as it lives in the URL (§28, §44, §69, §72) |
| `delivery.ts` | Whether a project is where it should be (§8, §48) |
| `drilldown.ts` | The way back from a drill-down (§44, §72) |
| `entityViewParams.ts` | A saved view as an address: which keys belong to a view, the params a view sets, whether it fits a list, and the default one |
| `SavedViewMenu.tsx` | The saved views of one entity list (§46) |
| `sla.ts` | Where a ticket stands against the clock it is measured on (§8, §48) |
| `useEntityView.ts` | The data layer every entity page shares (§7, §71) |

## Folders

- [`src/entities/EntityChrome`](EntityChrome/docs.md) — EntityChrome
- [`src/entities/detail`](detail/docs.md) — detail
- [`src/entities/list`](list/docs.md) — The shared list-page plumbing: data, table, pager

## Tests

`drilldown.test.ts`, `SavedViewMenu.menu.test.tsx`, `SavedViewMenu.test.tsx`, `sla.policy.test.ts`, `standing.test.ts`.

## Entry points and exports

- `analysisDraft.ts` — `DRAFT_KEYS`, `readDraft`, `draftDimensions`, `draftMeasures`, `draftIsRunnable`
- `delivery.ts` — `behindOn`, `projectStanding`
- `drilldown.ts` — `withOrigin`, `readOrigin`, `describeOrigin`
- `entityViewParams.ts` — `VIEW_KEYS`, `statesItsOwnView`, `paramsForView`, `fitsAList`, `defaultView`
- `SavedViewMenu.tsx` — `nearestPageSize`, `snapshotOf`, `describeSnapshot`, `SavedViewMenu`
- `sla.ts` — `slaStanding`, `duration`
- `useEntityView.ts` — `useEntityView`, `defaultView`, `fitsAList`, `paramsForView`, `statesItsOwnView`

## Neighbours

Uses: [`src/api`](../api/docs.md), [`src/components/explorer/SavedSearchForm`](../components/explorer/SavedSearchForm/docs.md), [`src/hooks`](../hooks/docs.md), [`src/lib`](../lib/docs.md), [`src/settings`](../settings/docs.md).

Used by: [`src/components`](../components/docs.md), [`src/components/analysis`](../components/analysis/docs.md), [`src/components/decisions`](../components/decisions/docs.md), [`src/pages/AnalyticsPage`](../pages/AnalyticsPage/docs.md), [`src/pages/ChartBuilderPage`](../pages/ChartBuilderPage/docs.md), [`src/pages/ChartBuilderPage/parts`](../pages/ChartBuilderPage/parts/docs.md), [`src/pages/DashboardPage/parts`](../pages/DashboardPage/parts/docs.md), [`src/pages/MapsPage`](../pages/MapsPage/docs.md), [`src/pages/admin/QualityPage`](../pages/admin/QualityPage/docs.md), [`src/pages/entities/DevicesFleetPage`](../pages/entities/DevicesFleetPage/docs.md), [`src/pages/entities/OrdersLedgerPage`](../pages/entities/OrdersLedgerPage/docs.md), [`src/pages/entities/ProjectDeliveryPage`](../pages/entities/ProjectDeliveryPage/docs.md), [`src/pages/entities/ProjectsPortfolioPage`](../pages/entities/ProjectsPortfolioPage/docs.md), [`src/pages/entities/TasksBoardPage`](../pages/entities/TasksBoardPage/docs.md), and 2 more.

Part of [`src`](../docs.md).
