# `src/components/records` — Records

Pieces every record page uses: editing and the record form, bulk changes, tags, the favourite star, breakdown panels and the shared record-page hook (§7–9).

## Files

| File | What it is |
| --- | --- |
| `BreakdownPanels.tsx` | The glass design's breakdown panels for the record lists (§7) |
| `bulkRows.ts` | Reading a row for a bulk action: whether a click opens it, what to call it, and why a change is refused |
| `FavoriteStar.tsx` | Starring anything, from wherever it is (§38) |
| `TagPicker.tsx` | The tags on one record, and changing them (§37) |
| `useBulk.tsx` | The most records a comparison may hold — `compare.MAX_RECORDS` on the server |
| `useRecordEditing.tsx` | Creating, editing and deleting a record, from any page (§9, §43, §73) |
| `useRecordPage.tsx` | The half three work pages share: one record, loaded, and written a field at a time (§8, §9, §73) |

## Folders

- [`src/components/records/BulkDialog`](BulkDialog/docs.md) — BulkDialog
- [`src/components/records/RecordForm`](RecordForm/docs.md) — RecordForm

## Tests

`BreakdownPanels.test.tsx`, `RecordForm.controls.test.tsx`, `RecordForm.movingCardBetween.test.tsx`, `RecordForm.test.tsx`, `RecordFormStates.test.tsx`, `useBulk.approvalRuleChange.test.tsx`, `useBulk.test.tsx`, `useRecordPage.serial.test.tsx`.

## Entry points and exports

- `BreakdownPanels.tsx` — `BarPanel`, `StatePanel`, `TriageTile`
- `bulkRows.ts` — `opensRecord`, `nameOf`, `BULK_REFUSAL`, `updateRefusal`
- `FavoriteStar.tsx` — `FavoriteStar`
- `TagPicker.tsx` — `TagPicker`, `TagChip`
- `useBulk.tsx` — `useBulk`, `opensRecord`
- `useRecordEditing.tsx` — `useRecordEditing`, `NewRecordButton`, `RecordActions`
- `useRecordPage.tsx` — `useRecordPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/auth`](../../auth/docs.md), [`src/components`](../docs.md), [`src/components/decisions`](../decisions/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/components/explorer`](../explorer/docs.md), [`src/components/explorer/ExplorerResults`](../explorer/ExplorerResults/docs.md), [`src/components/planning/TaskPlanning`](../planning/TaskPlanning/docs.md), [`src/entities/detail`](../../entities/detail/docs.md), [`src/entities/list`](../../entities/list/docs.md), [`src/pages/DataExplorerPage`](../../pages/DataExplorerPage/docs.md), [`src/pages/EntityDetailPage`](../../pages/EntityDetailPage/docs.md), [`src/pages/entities/CustomersPage`](../../pages/entities/CustomersPage/docs.md), [`src/pages/entities/DevicesFleetPage`](../../pages/entities/DevicesFleetPage/docs.md), [`src/pages/entities/OrdersLedgerPage`](../../pages/entities/OrdersLedgerPage/docs.md), [`src/pages/entities/ProjectDeliveryPage`](../../pages/entities/ProjectDeliveryPage/docs.md), [`src/pages/entities/ProjectsPortfolioPage`](../../pages/entities/ProjectsPortfolioPage/docs.md), [`src/pages/entities/TaskDetailPage`](../../pages/entities/TaskDetailPage/docs.md), [`src/pages/entities/TasksBoardPage`](../../pages/entities/TasksBoardPage/docs.md), and 3 more.

Part of [`src/components`](../docs.md).
