# `src/components/kanban/LaneColumn` — LaneColumn

One column of a board: its header, its cards, and the ways to change it (§18).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | One column of a board: its header, its cards, and the ways to change it (§18). |
| `LaneDialogs.tsx` | Rename, limit and remove — each seeded from the lane when it opens. |
| `LaneHeader.tsx` | The lane's name, its done mark, its count against its limit, and its menu. |

## Entry points and exports

- `index.tsx` — the folder's import: `LaneColumn`
- `LaneDialogs.tsx` — `LaneDialogs`
- `LaneHeader.tsx` — `LaneHeader`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components/kanban`](../docs.md), [`src/components/kanban/useBoardDrag`](../useBoardDrag/docs.md).

Used by: [`src/pages/KanbanPage`](../../../pages/KanbanPage/docs.md), [`src/pages/OnboardingPage/previews`](../../../pages/OnboardingPage/previews/docs.md), [`src/pages/showcase/docs/templates`](../../../pages/showcase/docs/templates/docs.md).

Part of [`src/components/kanban`](../docs.md).
