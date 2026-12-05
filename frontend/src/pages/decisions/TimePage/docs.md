# `src/pages/decisions/TimePage` — TimePage

Only offered to a reader who approves time.

## Files

| File | What it is |
| --- | --- |
| `AddRow.tsx` | Pick a work item to add as an empty row of the grid. |
| `CellInput.tsx` | One cell of the grid: hours as typed, saved on blur or Enter. |
| `confirmSubmit.tsx` | Ask before a week is submitted, with an optional note for the approver. |
| `DayCards.tsx` | The week as one card per day, on a phone where the grid does not fit. |
| `EntriesView.tsx` | Every entry in a range, filtered by billable. |
| `EntryRows.tsx` | Time entries as rows, each with its source, note and edit/remove. |
| `index.tsx` | Only offered to a reader who approves time. |
| `ReportsView.tsx` | Where the hours went, grouped and filtered in the address, with an export. |
| `TeamView.tsx` | The team's weeks for an approver: each person's total and where their sheet stands. |
| `timeCopy.ts` | Moves to another tab or week; places are pushed, adjustments replaced. |
| `useWeekView.ts` | One person's week: its grid, the cell writes, submitting and removing entries. |
| `WeekGrid.tsx` | The week as a grid: one row per work item, a cell per day typed in hours. |
| `WeekHead.tsx` | The week's navigation, its status and actions, its numbers, and why it is locked. |
| `WeekView.tsx` | One person's week: the grid (or day cards on a phone), its entries and the log dialog. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (TimePage)`
- `AddRow.tsx` — `AddRow`
- `CellInput.tsx` — `CellInput`
- `confirmSubmit.tsx` — `confirmSubmit`
- `DayCards.tsx` — `DayCards`
- `EntriesView.tsx` — `EntriesView`
- `EntryRows.tsx` — `EntryRows`
- `ReportsView.tsx` — `ReportsView`
- `TeamView.tsx` — `TeamView`
- `timeCopy.ts` — `SHEET_TONE`, `SHEET_LABEL`, `weekLabel`, `useDevice`
- `useWeekView.ts` — `useWeekView`
- `WeekGrid.tsx` — `WeekGrid`
- `WeekHead.tsx` — `WeekHead`
- `WeekView.tsx` — `WeekView`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/auth`](../../../auth/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/decisions`](../../../components/decisions/docs.md), [`src/components/icons`](../../../components/icons/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/decisions`](../docs.md).
