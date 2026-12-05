# `src/components/calendar` — Calendar parts

The calendar's pieces (§19): the month grid, the event drawer and editor (subfolders), the side column, invitation answers and weekday codes.

## Files

| File | What it is |
| --- | --- |
| `CalendarAside.tsx` | The column beside the calendar (§19): a month to jump through, the invitations waiting on an answer, and the kinds of event as toggles. |
| `ResponseButtons.tsx` | Answering an invitation (§19, §64). |
| `weekdays.ts` | Weekday codes, in the order a week runs (§19). |

## Folders

- [`src/components/calendar/EventDrawer`](EventDrawer/docs.md) — EventDrawer
- [`src/components/calendar/EventEditor`](EventEditor/docs.md) — EventEditor
- [`src/components/calendar/MonthGrid`](MonthGrid/docs.md) — MonthGrid

## Tests

`EventEditor.test.tsx`.

## Entry points and exports

- `CalendarAside.tsx` — `colourByCategory`, `CalendarAside`
- `ResponseButtons.tsx` — `ResponseButtons`
- `weekdays.ts` — `WEEKDAY_CODES`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/pages/CalendarPage`](../../pages/CalendarPage/docs.md).

Part of [`src/components`](../docs.md).
