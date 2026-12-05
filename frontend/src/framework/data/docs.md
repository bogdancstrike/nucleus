# `src/framework/data` — Data views

`QueryBoundary`, `DataTable` with `useTableState`, and `ConfirmAction`: a query's states, a server-paged table and a confirmed mutation.

## Files

| File | What it is |
| --- | --- |
| `ConfirmAction.tsx` | The button's label. |
| `DataTable.tsx` | A column's key, or its `dataIndex` joined with dots — what the server is told to sort by. |
| `QueryBoundary.tsx` | The default test for "nothing to show": an empty list, or an `items` list that is empty. |
| `useTableState.ts` | A server-paged table's position, as the API is asked for it. |

## Tests

`ConfirmAction.test.tsx`, `DataTable.test.tsx`, `QueryBoundary.test.tsx`.

## Entry points and exports

- `ConfirmAction.tsx` — `ConfirmAction`
- `DataTable.tsx` — `DataTable`
- `QueryBoundary.tsx` — `isEmptyAnswer`, `QueryBoundary`
- `useTableState.ts` — `useTableState`

## Neighbours

Uses: [`src/components`](../../components/docs.md), [`src/components/listing`](../../components/listing/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/framework`](../docs.md).

Part of [`src/framework`](../docs.md).
