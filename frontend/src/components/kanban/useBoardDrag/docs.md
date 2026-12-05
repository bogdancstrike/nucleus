# `src/components/kanban/useBoardDrag` — useBoardDrag

Drag a card between lanes — by pointer, by touch, and by keyboard (§18, §54).

## Files

| File | What it is |
| --- | --- |
| `dom.ts` | What the engine reads from and writes to the page: lanes, cards, scrolling edges, the lifted copy. |
| `DropGap.tsx` | The gap a carried card will land in. |
| `index.tsx` | Drag a card between lanes — by pointer, by touch, and by keyboard (§18, §54). |
| `keyboardGesture.ts` | "In review, position 2 of 5". |
| `pointerGesture.ts` | What a gesture needs from the engine. |
| `renderLane.tsx` | A lane's cards with the gap opened where the carried card would land. |
| `types.ts` | The drag engine's shapes: where a card would land, the drag in progress, and what a board tells the engine. |

## Entry points and exports

- `index.tsx` — the folder's import: `DropGap`, `useBoardDrag`
- `dom.ts` — `MOUSE_SLOP`, `TOUCH_HOLD_MS`, `TOUCH_SLOP`, `EDGE`, `MAX_SPEED`, `inLane`, `refocus`, `findDropTarget`…
- `DropGap.tsx` — `DropGap`
- `keyboardGesture.ts` — `keyboardStep`
- `pointerGesture.ts` — `startPointerGesture`
- `renderLane.tsx` — `renderLaneItems`

## Neighbours


Used by: [`src/components/kanban`](../docs.md), [`src/components/kanban/LaneColumn`](../LaneColumn/docs.md), [`src/components/planning/TaskPlanning`](../../planning/TaskPlanning/docs.md), [`src/pages/KanbanPage`](../../../pages/KanbanPage/docs.md), [`src/pages/OnboardingPage/previews`](../../../pages/OnboardingPage/previews/docs.md), [`src/pages/entities/TasksBoardPage`](../../../pages/entities/TasksBoardPage/docs.md), [`src/pages/recordsAnalytics/ContractsPage`](../../../pages/recordsAnalytics/ContractsPage/docs.md), [`src/pages/showcase/docs/templates`](../../../pages/showcase/docs/templates/docs.md), [`src/pages/work/SprintsPage`](../../../pages/work/SprintsPage/docs.md).

Part of [`src/components/kanban`](../docs.md).
