# `src/entities/list` — The shared list-page plumbing: data, table, pager

The shared list-page plumbing: data, table, pager. Layout stays with each page.

## Files

| File | What it is |
| --- | --- |
| `EntityPager.tsx` | The pager under a list whose rows are cards rather than a table — shown only when there is more than one page, and writing the default size as nothing. |
| `EntityTable.tsx` | The table every tabular entity list draws (§7): a card with the bulk bar above the rows, a row that opens its record, the list's empty state, and a pager and sort written to the address. |
| `index.ts` | The shared list-page plumbing: data, table, pager. |
| `paging.ts` | How an entity list's table and pager write their page, size and sort to the address. |
| `useEntityList.ts` | The plumbing every entity list repeats (§7), once: the dataset's view, its rows, the record drawer that opens a new record on its own page, and the bulk selection built from the list's own request. |

## Entry points and exports

- `index.ts` — the folder's import: `useEntityBulk`, `useEntityList`, `EntityTable`, `EntityPager`, `showRange`, `tableChange`, `tablePagination`
- `EntityPager.tsx` — `EntityPager`
- `EntityTable.tsx` — `EntityTable`
- `paging.ts` — `showRange`, `tableChange`, `tablePagination`
- `useEntityList.ts` — `useEntityList`, `useEntityBulk`

## Neighbours

Uses: [`src/components/records`](../../components/records/docs.md), [`src/entities`](../docs.md).

Used by: [`src/pages/entities/CustomersPage`](../../pages/entities/CustomersPage/docs.md), [`src/pages/entities/DevicesFleetPage`](../../pages/entities/DevicesFleetPage/docs.md), [`src/pages/entities/OrdersLedgerPage`](../../pages/entities/OrdersLedgerPage/docs.md), [`src/pages/entities/ProjectsPortfolioPage`](../../pages/entities/ProjectsPortfolioPage/docs.md), [`src/pages/entities/TasksBoardPage`](../../pages/entities/TasksBoardPage/docs.md), [`src/pages/entities/TicketsQueuePage`](../../pages/entities/TicketsQueuePage/docs.md).

Part of [`src/entities`](../docs.md).
