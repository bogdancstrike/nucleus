# `src/components/planning/Gantt` — Gantt

The Gantt chart (§18): rows of work, bars in time, arrows between them.

## Files

| File | What it is |
| --- | --- |
| `GanttBar.tsx` | The drawn window's width: a bar is cut to it, so a bar that started before the window still shows its title at the window's left edge instead of hiding it beneath the label column. |
| `GanttLinks.tsx` | The dependency arrows — red where a preview or the plan breaks one — and the draft arrow while linking. |
| `GanttScale.tsx` | The two-row time scale over the chart, and the Today flag. |
| `gestures.ts` | Dragging a bar or one of its ends: whole days at a time, previewed (amber when it would break a dependency), written on release — or, with no travel, a press that opens the bar. |
| `GroupLabel.tsx` | A group row's label: fold it, its colour, its name and how many bars it holds. |
| `index.tsx` | The Gantt chart (§18): rows of work, bars in time, arrows between them. |
| `types.ts` | — |

## Entry points and exports

- `index.tsx` — the folder's import: `Gantt`
- `GanttBar.tsx` — `GroupSpan`, `Bar`
- `GanttLinks.tsx` — `GanttLinks`
- `GanttScale.tsx` — `GanttScale`
- `gestures.ts` — `startBarDrag`, `startLinkDrag`
- `GroupLabel.tsx` — `GroupLabel`

## Neighbours

Uses: [`src/api/planning`](../../../api/planning/docs.md), [`src/components/planning`](../docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/components/planning/TimelineView`](../TimelineView/docs.md).

Part of [`src/components/planning`](../docs.md).
