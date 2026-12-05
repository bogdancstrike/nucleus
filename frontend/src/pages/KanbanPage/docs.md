# `src/pages/KanbanPage` — KanbanPage

`/kanban` — boards whose columns are somebody's own (§18).

## Files

| File | What it is |
| --- | --- |
| `BoardActions.tsx` | The board picker, the board menu (add a lane, archive, delete) and New board. |
| `BoardFilters.tsx` | Search, kind, label and assignee — each in the address — and Clear. |
| `BoardLanes.tsx` | The lanes, the add-lane tile, and what the board says when it has nothing on it. |
| `index.tsx` | `/kanban` — boards whose columns are somebody's own (§18). |
| `useKanbanPage.tsx` | The address keys that are places rather than adjustments (§history). |
| `withCardMoved.ts` | The board as it will be once a move lands, for the optimistic update. |

## Entry points and exports

- `index.tsx` — the folder's import: `withCardMoved`, `default (KanbanPage)`
- `BoardActions.tsx` — `BoardActions`
- `BoardFilters.tsx` — `BoardFilters`
- `BoardLanes.tsx` — `BoardLanes`
- `useKanbanPage.tsx` — `useKanbanPage`
- `withCardMoved.ts` — `withCardMoved`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/kanban`](../../components/kanban/docs.md), [`src/components/kanban/CardDrawer`](../../components/kanban/CardDrawer/docs.md), [`src/components/kanban/LaneColumn`](../../components/kanban/LaneColumn/docs.md), [`src/components/kanban/useBoardDrag`](../../components/kanban/useBoardDrag/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
