# `src/components/kanban` — Kanban boards

Boards of cards in lanes (§18): the gallery, the card tile, the new-board modal; lanes, the card drawer and drag-and-drop are in subfolders.

## Files

| File | What it is |
| --- | --- |
| `BoardGallery.tsx` | What a reader sees when the address names no board (§18, §45). |
| `KanbanCardTile.tsx` | One card on a board (§18). |
| `NewBoardModal.tsx` | Creating a board (§10, §18). |

## Folders

- [`src/components/kanban/CardDrawer`](CardDrawer/docs.md) — CardDrawer
- [`src/components/kanban/LaneColumn`](LaneColumn/docs.md) — LaneColumn
- [`src/components/kanban/useBoardDrag`](useBoardDrag/docs.md) — useBoardDrag

## Tests

`BoardGallery.cov.test.tsx`, `NewBoardModal.test.tsx`.

## Entry points and exports

- `BoardGallery.tsx` — `BoardGallery`
- `KanbanCardTile.tsx` — `KIND_LABELS`, `KanbanCardTile`
- `NewBoardModal.tsx` — `previewKey`, `NewBoardModal`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/pages/KanbanPage`](../../pages/KanbanPage/docs.md), [`src/pages/showcase/docs/demos`](../../pages/showcase/docs/demos/docs.md).

Part of [`src/components`](../docs.md).
