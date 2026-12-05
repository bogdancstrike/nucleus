# `src/components/calendar/EventEditor` — EventEditor

Writing an event (§9, §19).

## Files

| File | What it is |
| --- | --- |
| `eventForm.ts` | The unit an interval counts, per repeat. |
| `index.tsx` | Writing an event (§9, §19). |
| `RepeatDetail.tsx` | How often a repeating event repeats, on which days, and until when. |

## Entry points and exports

- `index.tsx` — the folder's import: `recurrenceOf`, `EventEditor`
- `eventForm.ts` — `INTERVAL_UNIT`, `recurrenceOf`, `valuesOf`
- `RepeatDetail.tsx` — `RepeatDetail`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/components/calendar`](../docs.md), [`src/hooks`](../../../hooks/docs.md).

Used by: [`src/pages/CalendarPage`](../../../pages/CalendarPage/docs.md).

Part of [`src/components/calendar`](../docs.md).
