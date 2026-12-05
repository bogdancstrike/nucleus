# `src/components/dashboards` — Dashboards

Personal and shared dashboards (§45): the widget grid and card, the widget modal and kind picker, the creation wizard, sharing, and adding a saved thing to a dashboard. `grid/` holds layout arithmetic, `widgets/` what each kind draws.

## Files

| File | What it is |
| --- | --- |
| `AddToDashboard.tsx` | Putting something already saved onto a dashboard, from wherever it lives (§45). |
| `CreateDashboardWizard.tsx` | Creating a dashboard, in three steps (§10, §45). |
| `DashboardCard.tsx` | One dashboard in the gallery (§45). |
| `ShareDrawer.tsx` | Who can see this dashboard, and how they get to it (§45). |
| `WidgetBody.tsx` | What one widget shows, fetched from the endpoint that owns the question (§45). |
| `WidgetCard.tsx` | One widget on the grid: its frame, its controls, and its place (§45). |
| `WidgetGrid.tsx` | The grid a dashboard is laid out on (§45). |
| `WidgetKindPicker.tsx` | Choosing what a dashboard will hold, before it exists (§45). |
| `WidgetModal.tsx` | Choosing what a widget shows — with the widget drawn beside the form (§45). |

## Folders

- [`src/components/dashboards/grid`](grid/docs.md) — Dashboard grid arithmetic
- [`src/components/dashboards/kinds`](kinds/docs.md) — kinds
- [`src/components/dashboards/widgets`](widgets/docs.md) — Widget bodies
- [`src/components/dashboards/wizard`](wizard/docs.md) — The create-dashboard wizard steps

## Tests

`AddToDashboard.test.tsx`, `ShareDrawer.test.tsx`, `WidgetBody.cov.test.tsx`, `WidgetGrid.test.ts`, `WidgetModal.test.tsx`, `WidgetModules.cov.announcements.test.tsx`, `WidgetModules.cov.test.tsx`.

## Entry points and exports

- `AddToDashboard.tsx` — `describeHolding`, `AddToDashboard`
- `CreateDashboardWizard.tsx` — `CreateDashboardWizard`
- `DashboardCard.tsx` — `DashboardCard`
- `ShareDrawer.tsx` — `ShareDrawer`
- `WidgetBody.tsx` — `WidgetBody`
- `WidgetCard.tsx` — `WidgetCard`
- `WidgetGrid.tsx` — `WidgetGrid`
- `WidgetKindPicker.tsx` — `WidgetKindPicker`
- `WidgetModal.tsx` — `WidgetModal`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/components`](../docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/components/explorer/SavedSearchDrawer`](../explorer/SavedSearchDrawer/docs.md), [`src/pages/DashboardsPage`](../../pages/DashboardsPage/docs.md), [`src/pages/DashboardsPage/parts`](../../pages/DashboardsPage/parts/docs.md), [`src/pages/InsightsPage`](../../pages/InsightsPage/docs.md), [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md), [`src/pages/ReportsPage`](../../pages/ReportsPage/docs.md), [`src/pages/showcase/docs/demos`](../../pages/showcase/docs/demos/docs.md), [`src/pages/showcase/docs/templates`](../../pages/showcase/docs/templates/docs.md).

Part of [`src/components`](../docs.md).
