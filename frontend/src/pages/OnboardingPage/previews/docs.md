# `src/pages/OnboardingPage/previews` — previews

The live previews on the tour's stops: each a small, real rendering of the page's key component — the rule builder, an insight, a widget grid, a board, a workflow graph — fed static sample data from beside it. Nothing is fetched and nothing is saved.

## Files

| File | What it is |
| --- | --- |
| `ActivityPreview.tsx` | The activity feed: the real feed card, grouped by day. |
| `AdminPreview.tsx` | Administration: the real admin home — its area map, filtered to what this reader may open. |
| `AnalyticsPreview.tsx` | Analytics: the real stat cards and chart cards over a period. |
| `ApprovalsPreview.tsx` | The approvals inbox: the real queue rows, each with approve and reject. |
| `AuditPreview.tsx` | The audit log: who changed what, each entry opening to the real diff. |
| `CalendarPreview.tsx` | The calendar: the real month grid, sample events on their days. |
| `ChartBuilderPreview.tsx` | The chart builder: the question as one bar, the real chart card drawing the answer. |
| `ChatPreview.tsx` | Team chat: the real channel rail beside a channel's real messages. |
| `FilesPreview.tsx` | Files: the real file table, with sample files in a folder. |
| `FixedQueries.tsx` | A real component that reads its own query, given fixed data instead: the cache is seeded under the component's own keys and never refetches, so the component draws exactly as on its page and asks the server for… |
| `FormPreview.tsx` | A published form, drawn by the real form renderer. |
| `HealthPreview.tsx` | System health: each service's state beside the real latency chart. |
| `ImportPreview.tsx` | An import: the real column mapping and the real preview, a bad row marked before anything is written. |
| `index.tsx` | The live previews on the tour's stops: each a small, real rendering of the page's key component — the rule builder, an insight, a widget grid, a board, a workflow graph — fed static sample data from beside it. |
| `InsightPreview.tsx` | An insight page: the real insight blocks — KPIs, a chart, a ranking and a map. |
| `KanbanPreview.tsx` | A kanban board: the real lanes and the real card tiles, with sample cards. |
| `NotificationsPreview.tsx` | The notification centre: the real list, grouped by day, with unread marked. |
| `PalettePreview.tsx` | The command palette as Ctrl K opens it: the real entries this reader would get — pages, actions, settings — drawn with the palette's own parts. |
| `PreviewStage.tsx` | A page region drawn at the width it has on a desk, then scaled to fit the stop — so a preview looks like the page rather than a squeezed copy of it. |
| `RecordsPreview.tsx` | A records page — customers here — with its headline numbers and the real results table. |
| `ReportPreview.tsx` | A report: its chart and its table, as the report page lays them out, on a schedule. |
| `RolesPreview.tsx` | Roles and permissions: the real matrix, roles against permissions. |
| `RulesPreview.tsx` | The Data Explorer: the real rule builder holding a saved question, and the real results under it. |
| `sample.ts` | Sample data shared by more than one preview. |
| `SearchPreview.tsx` | Global search: the real results list, grouped by dataset, the term marked where it matched. |
| `WidgetsPreview.tsx` | My dashboards: the real widget grid, each widget the real card it draws. |
| `WorkflowPreview.tsx` | A workflow on the real canvas: a trigger, a branch and two actions. |
| `WorldMapPreview.tsx` | Maps: the real world map, records pinned by city and sized by what is measured. |

## Tests

`previews.test.tsx`.

## Entry points and exports

- `index.tsx` — the folder's import: `LIVE_PREVIEWS`, `loadPreview`, `LivePreviewFrame`
- `ActivityPreview.tsx` — `default (ActivityPreview)`
- `AdminPreview.tsx` — `default (AdminPreview)`
- `AnalyticsPreview.tsx` — `default (AnalyticsPreview)`
- `ApprovalsPreview.tsx` — `default (ApprovalsPreview)`
- `AuditPreview.tsx` — `default (AuditPreview)`
- `CalendarPreview.tsx` — `default (CalendarPreview)`
- `ChartBuilderPreview.tsx` — `default (ChartBuilderPreview)`
- `ChatPreview.tsx` — `default (ChatPreview)`
- `FilesPreview.tsx` — `default (FilesPreview)`
- `FixedQueries.tsx` — `FixedQueries`
- `FormPreview.tsx` — `default (FormPreview)`
- `HealthPreview.tsx` — `default (HealthPreview)`
- `ImportPreview.tsx` — `default (ImportPreview)`
- `InsightPreview.tsx` — `default (InsightPreview)`
- `KanbanPreview.tsx` — `default (KanbanPreview)`
- `NotificationsPreview.tsx` — `default (NotificationsPreview)`
- `PalettePreview.tsx` — `default (PalettePreview)`
- `PreviewStage.tsx` — `PreviewStage`
- `RecordsPreview.tsx` — `default (RecordsPreview)`
- `ReportPreview.tsx` — `default (ReportPreview)`
- `RolesPreview.tsx` — `default (RolesPreview)`
- `RulesPreview.tsx` — `default (RulesPreview)`
- `sample.ts` — `TICKET_FIELDS`, `SAMPLE_TREE`
- `SearchPreview.tsx` — `default (SearchPreview)`
- `WidgetsPreview.tsx` — `default (WidgetsPreview)`
- `WorkflowPreview.tsx` — `default (WorkflowPreview)`
- `WorldMapPreview.tsx` — `default (WorldMapPreview)`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../../components/docs.md), [`src/components/CommandPalette`](../../../components/CommandPalette/docs.md), [`src/components/audit`](../../../components/audit/docs.md), [`src/components/calendar/MonthGrid`](../../../components/calendar/MonthGrid/docs.md), [`src/components/collab/ChannelRail`](../../../components/collab/ChannelRail/docs.md), [`src/components/collab/MessageItem`](../../../components/collab/MessageItem/docs.md), [`src/components/dashboards`](../../../components/dashboards/docs.md), [`src/components/decisions`](../../../components/decisions/docs.md), [`src/components/explorer`](../../../components/explorer/docs.md), [`src/components/explorer/ConditionBuilder`](../../../components/explorer/ConditionBuilder/docs.md), [`src/components/explorer/ExplorerResults`](../../../components/explorer/ExplorerResults/docs.md), [`src/components/health`](../../../components/health/docs.md), [`src/components/insights`](../../../components/insights/docs.md), [`src/components/kanban/LaneColumn`](../../../components/kanban/LaneColumn/docs.md), [`src/components/kanban/useBoardDrag`](../../../components/kanban/useBoardDrag/docs.md), [`src/components/maps`](../../../components/maps/docs.md), [`src/components/workflows/WorkflowCanvas`](../../../components/workflows/WorkflowCanvas/docs.md), [`src/framework`](../../../framework/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/ActivityPage`](../../ActivityPage/docs.md), [`src/pages/ActivityPage/parts`](../../ActivityPage/parts/docs.md), [`src/pages/FilesPage`](../../FilesPage/docs.md), [`src/pages/GlobalSearchPage`](../../GlobalSearchPage/docs.md), [`src/pages/ImportPage`](../../ImportPage/docs.md), [`src/pages/NotificationsPage`](../../NotificationsPage/docs.md), [`src/pages/NotificationsPage/parts`](../../NotificationsPage/parts/docs.md), [`src/pages/RolesPage`](../../RolesPage/docs.md), [`src/pages/admin`](../../admin/docs.md), [`src/pages/decisions/ApprovalsPage`](../../decisions/ApprovalsPage/docs.md), [`src/styles`](../../../styles/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/pages/OnboardingPage`](../docs.md).

Part of [`src/pages/OnboardingPage`](../docs.md).
