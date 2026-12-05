# `src/pages/CalendarPage` — CalendarPage

`/calendar` — a window of time, and what is in it (§19, §20).

## Files

| File | What it is |
| --- | --- |
| `Agenda.tsx` | A list of what is coming, grouped by day. |
| `CalendarBar.tsx` | Back, forward and today; the period's title; the kind filter and whose events. |
| `index.tsx` | `/calendar` — a window of time, and what is in it (§19, §20). |
| `useCalendarPage.ts` | The calendar's state: the view, day and filters in the address, the open and edited events, the window query, answering an invitation and the optimistic reschedule — and the palette commands. |
| `views.ts` | The address keys that are places rather than adjustments (§history). |
| `WeekHours.tsx` | A week, as an hour grid. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (CalendarPage)`
- `Agenda.tsx` — `Agenda`
- `CalendarBar.tsx` — `CalendarBar`
- `useCalendarPage.ts` — `useCalendarPage`
- `views.ts` — `PLACES`, `VIEW_LABELS`, `asView`
- `WeekHours.tsx` — `WeekHours`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/calendar`](../../components/calendar/docs.md), [`src/components/calendar/EventDrawer`](../../components/calendar/EventDrawer/docs.md), [`src/components/calendar/EventEditor`](../../components/calendar/EventEditor/docs.md), [`src/components/calendar/MonthGrid`](../../components/calendar/MonthGrid/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
