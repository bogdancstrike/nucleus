# `src/components/planning` — Work planning

Timelines, sprints and boards (§18): the Gantt arithmetic and chart, project timeline, sprint charts and modals; `BoardExtras/`, `Gantt/`, `TaskPlanning/` and `TimelineView/` hold the larger parts.

## Files

| File | What it is |
| --- | --- |
| `gantt.ts` | The arithmetic of the timeline (§18), kept out of the component so it can be read and tested without a chart on screen. |
| `PlanItem.tsx` | The one-letter badge a backlog row starts with, as Jira draws it. |
| `ProjectTimeline.tsx` | One project's work on the timeline — the same chart as /timeline, scoped (§18). |
| `SprintCharts.tsx` | The two charts a sprint is judged by (§18). |
| `SprintModals.tsx` | Plan a sprint, or change one: name, goal, dates and capacity. |
| `useProjects.ts` | The projects a planning page can be narrowed to, active ones first. |

## Folders

- [`src/components/planning/BoardExtras`](BoardExtras/docs.md) — BoardExtras
- [`src/components/planning/Gantt`](Gantt/docs.md) — Gantt
- [`src/components/planning/TaskPlanning`](TaskPlanning/docs.md) — TaskPlanning
- [`src/components/planning/TimelineView`](TimelineView/docs.md) — TimelineView

## Tests

`BoardExtras.test.tsx`, `gantt.test.ts`, `Gantt.test.tsx`, `TaskPlanning.test.tsx`.

## Entry points and exports

- `gantt.ts` — `ZOOMS`, `toDay`, `fromDay`, `shortDate`, `windowFor`, `ticks`, `geometry`, `dragged`…
- `PlanItem.tsx` — `KindBadge`, `Points`, `PlanItem`
- `ProjectTimeline.tsx` — `ProjectTimeline`
- `SprintCharts.tsx` — `BurndownChart`, `VelocityChart`
- `SprintModals.tsx` — `SprintFormModal`, `CompleteSprintModal`
- `useProjects.ts` — `useProjects`, `projectOptions`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/api/planning`](../../api/planning/docs.md), [`src/components`](../docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/pages/entities/ProjectDeliveryPage`](../../pages/entities/ProjectDeliveryPage/docs.md), [`src/pages/work`](../../pages/work/docs.md), [`src/pages/work/SprintsPage`](../../pages/work/SprintsPage/docs.md).

Part of [`src/components`](../docs.md).
