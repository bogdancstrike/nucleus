# `src/components/planning/TaskPlanning` — TaskPlanning

A task page's place in the plan (§18): points, dates, epic, sprint, flag, cover, watchers and recurrence down the side; subtasks and dependencies in the middle; a checklist that can be reordered by dragging.

## Files

| File | What it is |
| --- | --- |
| `index.ts` | A task page's place in the plan (§18): points, dates, epic, sprint, flag, cover, watchers and recurrence down the side; subtasks and dependencies in the middle; a checklist that can be reordered by dragging. |
| `PlanningFlags.tsx` | Blocked (and why), milestone, and the card's cover colour — all fields on the task itself. |
| `PlanningSide.tsx` | The side card: points, start, epic, sprint, milestone, flag, cover, watchers, repeat. |
| `RecurrenceModal.tsx` | How a task repeats: daily, weekly on chosen days, monthly, or every N days/weeks. |
| `ReorderableChecklist.tsx` | A checklist whose steps can be dragged into a new order (and ticked, added, removed). |
| `SaveAsTemplate.tsx` | "Save as template" — the task's title, checklist, estimate and labels, for next time. |
| `shared.ts` | Exports `COVERS`, `WEEKDAYS`, `useTaskPlanning`, `useRefresh`, `SAVE_FAILED`. |
| `TaskRelations.tsx` | Subtasks (and, for an epic, its stories) and what this waits on / holds up. |

## Entry points and exports

- `index.ts` — the folder's import: `useTaskPlanning`, `TaskPlanningSide`, `TaskRelations`, `ReorderableChecklist`, `SaveAsTemplateButton`
- `PlanningFlags.tsx` — `PlanningFlags`
- `PlanningSide.tsx` — `TaskPlanningSide`
- `RecurrenceModal.tsx` — `RecurrenceModalInner`, `RecurrenceModal`
- `ReorderableChecklist.tsx` — `ReorderableChecklist`
- `SaveAsTemplate.tsx` — `SaveAsTemplateButtonInner`, `SaveAsTemplateButton`
- `shared.ts` — `COVERS`, `WEEKDAYS`, `useTaskPlanning`, `useRefresh`, `SAVE_FAILED`
- `TaskRelations.tsx` — `Related`, `TaskRelations`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/planning`](../../../api/planning/docs.md), [`src/components`](../../docs.md), [`src/components/icons`](../../icons/docs.md), [`src/components/kanban/useBoardDrag`](../../kanban/useBoardDrag/docs.md), [`src/components/planning`](../docs.md), [`src/components/records`](../../records/docs.md), [`src/lib`](../../../lib/docs.md), [`src/settings`](../../../settings/docs.md).

Used by: [`src/pages/entities/TaskDetailPage`](../../../pages/entities/TaskDetailPage/docs.md).

Part of [`src/components/planning`](../docs.md).
