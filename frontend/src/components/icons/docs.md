# `src/components/icons` — Area icon sets

Stroke icons for the areas the shared `NxIcon` set does not cover, all on its 24-unit grid and round stroke so they sit beside it.

## Files

| File | What it is |
| --- | --- |
| `AstIcon.tsx` | The assistant's stroke icons, on the same 24-unit grid and round stroke as `NxIcon` |
| `ChartKindIcon.tsx` | A small line drawing of each chart kind, in the design's stroke style |
| `CoIcon.tsx` | Collaboration's own stroke icons, drawn to the same grid and stroke as `NxIcon` (24 units, round 1.9) so they sit in the menu beside the design's |
| `FdIcon.tsx` | The Find area's extra stroke icons, drawn on the same 24-unit grid and round stroke as `NxIcon` so they sit beside the shell's icons unnoticed |
| `KnIcon.tsx` | Stroke icons for Ask your documents and Insights, drawn on NxIcon's grid with its stroke so they sit in the navigation as one family |
| `PlanIcon.tsx` | The planning area's stroke icons, on `NxIcon`'s 24-unit grid and round stroke so they sit in the navigation beside the shell's own |
| `StrokeIcon.tsx` | One SVG path on the 24-unit grid |
| `TdIcon.tsx` | Icons the Time & decisions pages need and the shared set does not have, drawn the same way as `NxIcon` — one path on a 24-unit grid, a round 1.9 stroke — so they sit beside it as one family |

## Tests

`icons.test.tsx`.

## Entry points and exports

- `AstIcon.tsx` — `AstIcon`
- `ChartKindIcon.tsx` — `ChartKindIcon`
- `CoIcon.tsx` — `CoIcon`
- `FdIcon.tsx` — `FdIcon`
- `KnIcon.tsx` — `KnIcon`
- `PlanIcon.tsx` — `PlanIcon`
- `StrokeIcon.tsx` — `StrokeIcon`, `iconClass`
- `TdIcon.tsx` — `TdIcon`

## Neighbours

Uses: [`src/api`](../../api/docs.md).

Used by: [`src/app/navigation`](../../app/navigation/docs.md), [`src/components`](../docs.md), [`src/components/assistant`](../assistant/docs.md), [`src/components/assistant/chat`](../assistant/chat/docs.md), [`src/components/decisions`](../decisions/docs.md), [`src/components/docs`](../docs/docs.md), [`src/components/explorer/ConditionBuilder`](../explorer/ConditionBuilder/docs.md), [`src/components/knowledge`](../knowledge/docs.md), [`src/components/knowledge/ask`](../knowledge/ask/docs.md), [`src/components/planning/TaskPlanning`](../planning/TaskPlanning/docs.md), [`src/pages/AssistantPage`](../../pages/AssistantPage/docs.md), [`src/pages/ChartBuilderPage/parts`](../../pages/ChartBuilderPage/parts/docs.md), [`src/pages/DataExplorerPage`](../../pages/DataExplorerPage/docs.md), [`src/pages/DocumentsPage/parts`](../../pages/DocumentsPage/parts/docs.md), and 8 more.

Part of [`src/components`](../docs.md).
