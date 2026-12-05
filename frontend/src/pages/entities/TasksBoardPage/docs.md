# `src/pages/entities/TasksBoardPage` — TasksBoardPage

Tasks as a board (§7, §18, §33, §73).

## Files

| File | What it is |
| --- | --- |
| `BoardToolbar.tsx` | The board's own controls: the other views, swimlanes, epic, mine, lane limits and the shortcuts. |
| `index.tsx` | Tasks as a board (§7, §18, §33, §73). |
| `laneCache.ts` | Moving a card between two lanes' cached pages by hand, so a drop lands exactly where the gap was drawn before the round trip. |
| `LaneHead.tsx` | A lane's heading: its state, and either its count (or WIP badge) or — while a card is over it — what the drop will do. |
| `TaskCard.tsx` | One card. |
| `TaskLane.tsx` | One status lane — in one swimlane, when the board is split. |
| `types.ts` | What the board asks for per lane, the row it gets back, and one move. |
| `useMoveTask.tsx` | What a lane is called on screen — the vocabulary, not the enum. |
| `useSwimlanes.ts` | Swimlanes (§18): each status lane is split by assignee, priority or epic. |
| `useTaskLanes.ts` | Each lane is its own query: its own total, its own page, its own order. |
| `useTasksBoard.ts` | Everything the board knows: its lanes and their queries, the swimlanes they are split into, the move that writes a drop, and the drag that makes one. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (TasksBoardPage)`
- `BoardToolbar.tsx` — `BoardToolbar`
- `laneCache.ts` — `withoutTask`, `withTask`
- `LaneHead.tsx` — `LaneHead`
- `TaskCard.tsx` — `TaskCard`
- `TaskLane.tsx` — `TaskLane`
- `types.ts` — `PER_LANE`, `COLUMNS`, `PER_LANE_SWIMMING`
- `useMoveTask.tsx` — `laneName`, `useMoveTask`
- `useSwimlanes.ts` — `useSwimlanes`
- `useTaskLanes.ts` — `useTaskLanes`
- `useTasksBoard.ts` — `useTasksBoard`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/planning`](../../../api/planning/docs.md), [`src/auth`](../../../auth/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/icons`](../../../components/icons/docs.md), [`src/components/kanban/useBoardDrag`](../../../components/kanban/useBoardDrag/docs.md), [`src/components/planning/BoardExtras`](../../../components/planning/BoardExtras/docs.md), [`src/components/records`](../../../components/records/docs.md), [`src/entities`](../../../entities/docs.md), [`src/entities/EntityChrome`](../../../entities/EntityChrome/docs.md), [`src/entities/list`](../../../entities/list/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/entities`](../docs.md).
