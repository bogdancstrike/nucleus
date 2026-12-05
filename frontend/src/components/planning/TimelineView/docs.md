# `src/components/planning/TimelineView` — TimelineView

The timeline with its controls and its writes (§18) — used whole by `/timeline` and, scoped to one project, by a project's delivery page.

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | The timeline with its controls and its writes (§18) — used whole by `/timeline` and, scoped to one project, by a project's delivery page. |
| `ScheduleWarning.tsx` | A move that left a dependant starting before its predecessor ends — shift them along, or keep it. |
| `state.ts` | Exports `DEFAULT_TIMELINE`. |
| `TimelineToolbar.tsx` | What a timeline bar's colours mean. |
| `useTimeline.tsx` | The timeline's window, its query, and the three writes on it: schedule (with undo), link and unlink. |

## Entry points and exports

- `index.tsx` — the folder's import: `DEFAULT_TIMELINE`, `TimelineView`
- `ScheduleWarning.tsx` — `ScheduleWarning`
- `state.ts` — `DEFAULT_TIMELINE`
- `TimelineToolbar.tsx` — `TimelineLegend`, `TimelineToolbar`
- `useTimeline.tsx` — `useTimeline`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/planning`](../../../api/planning/docs.md), [`src/components`](../../docs.md), [`src/components/planning`](../docs.md), [`src/components/planning/Gantt`](../Gantt/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/planning`](../docs.md), [`src/pages/work`](../../../pages/work/docs.md).

Part of [`src/components/planning`](../docs.md).
