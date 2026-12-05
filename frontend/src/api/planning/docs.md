# `src/api/planning` — Work planning (§18): the timeline, sprints and backlog, templates and recurring tasks

Work planning (§18): the timeline, sprints and backlog, templates and recurring tasks. Every one reads the same `tasks` rows the board does.

## Files

| File | What it is |
| --- | --- |
| `index.ts` | Work planning (§18): the timeline, sprints and backlog, templates and recurring tasks. |
| `timeline.ts` | The shapes of the timeline: bars, groups, dependencies and scheduling results. |
| `work.ts` | The shapes of sprints, the backlog, task planning, templates and lanes. |

## Entry points and exports

- `index.ts` — the folder's import: `* from ./timeline`, `* from ./work`, `planningApi`

## Neighbours

Uses: [`src/api`](../docs.md).

Used by: [`src/components/planning`](../../components/planning/docs.md), [`src/components/planning/BoardExtras`](../../components/planning/BoardExtras/docs.md), [`src/components/planning/Gantt`](../../components/planning/Gantt/docs.md), [`src/components/planning/TaskPlanning`](../../components/planning/TaskPlanning/docs.md), [`src/components/planning/TimelineView`](../../components/planning/TimelineView/docs.md), [`src/pages/entities/TasksBoardPage`](../../pages/entities/TasksBoardPage/docs.md), [`src/pages/work`](../../pages/work/docs.md), [`src/pages/work/SprintsPage`](../../pages/work/SprintsPage/docs.md), [`src/test/handlers`](../../test/handlers/docs.md).

Part of [`src/api`](../docs.md).
