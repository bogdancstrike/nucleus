# `src/components/calendar/MonthGrid` — MonthGrid

A month, six weeks of it (§19, §20).

## Files

| File | What it is |
| --- | --- |
| `EventChip.tsx` | What each arrow key moves a focused chip by, in days. |
| `hours.ts` | Occurrences bucketed by the day they belong to. |
| `index.tsx` | A month, six weeks of it (§19, §20). |

## Entry points and exports

- `index.tsx` — the folder's import: `EventChip`, `byDay`, `clock`, `hourLabel`, `hourOf`, `hourSpan`, `MonthGrid`
- `EventChip.tsx` — `EventChip`
- `hours.ts` — `byDay`, `clock`, `hourSpan`, `hourLabel`, `hourOf`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/calendar/EventDrawer`](../EventDrawer/docs.md), [`src/pages/CalendarPage`](../../../pages/CalendarPage/docs.md), [`src/pages/HomePage/parts`](../../../pages/HomePage/parts/docs.md), [`src/pages/OnboardingPage/previews`](../../../pages/OnboardingPage/previews/docs.md), [`src/pages/showcase/docs/templates`](../../../pages/showcase/docs/templates/docs.md).

Part of [`src/components/calendar`](../docs.md).
