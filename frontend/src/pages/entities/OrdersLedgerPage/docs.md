# `src/pages/entities/OrdersLedgerPage` — OrdersLedgerPage

Orders as a ledger (§7, §3).

## Files

| File | What it is |
| --- | --- |
| `columns.tsx` | The ledger's columns: money read down the right, the two chased states each their own. |
| `index.tsx` | Orders as a ledger (§7, §3). |
| `LedgerTotal.tsx` | The ledger's foot: revenue across the filtered set, as the server counted it. |
| `types.ts` | The fields the ledger asks for, and the row they come back as. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (OrdersLedgerPage)`
- `columns.tsx` — `orderColumns`
- `LedgerTotal.tsx` — `LedgerTotal`
- `types.ts` — `COLUMNS`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/explorer`](../../../components/explorer/docs.md), [`src/components/records`](../../../components/records/docs.md), [`src/entities`](../../../entities/docs.md), [`src/entities/EntityChrome`](../../../entities/EntityChrome/docs.md), [`src/entities/list`](../../../entities/list/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/entities`](../docs.md).
