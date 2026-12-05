# `src/pages/work/SprintsPage` — SprintsPage

`/sprints` — backlog, sprint planning, the running sprint's board, and how the sprints went (§18). Jira's and Taiga's shape, over the one work queue.

## Files

| File | What it is |
| --- | --- |
| `BacklogCard.tsx` | The ranked backlog: drag to rank, or into a sprint to plan it. |
| `constants.ts` | Exports `BACKLOG`, `BOARD_LANES`. |
| `index.tsx` | `/sprints` — backlog, sprint planning, the running sprint's board, and how the sprints went (§18). |
| `SprintBoard.tsx` | The running sprint as a board: status lanes, the task board's drag and write. |
| `SprintColumn.tsx` | One open sprint: its dates, goal and capacity, its actions, and the work planned into it — a drop target. |
| `SprintPlanning.tsx` | The open sprints beside the backlog, with the drag between them. |
| `SprintReports.tsx` | Burndown, velocity and the report of one sprint. |
| `useSprintsPage.tsx` | Sprint planning's state: the project and tab in the address, the sprints and their details, the backlog, the drag that plans and ranks, and the sprint writes (save, complete, remove). |

## Entry points and exports

- `index.tsx` — the folder's import: `default (SprintsPage)`
- `BacklogCard.tsx` — `BacklogCard`
- `constants.ts` — `BACKLOG`, `BOARD_LANES`
- `SprintBoard.tsx` — `SprintBoard`
- `SprintColumn.tsx` — `SprintColumn`
- `SprintPlanning.tsx` — `SprintPlanning`
- `SprintReports.tsx` — `SprintReports`
- `useSprintsPage.tsx` — `useSprintsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/planning`](../../../api/planning/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/kanban/useBoardDrag`](../../../components/kanban/useBoardDrag/docs.md), [`src/components/planning`](../../../components/planning/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/work`](../docs.md).
