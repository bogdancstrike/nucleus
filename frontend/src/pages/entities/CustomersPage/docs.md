# `src/pages/entities/CustomersPage` — CustomersPage

Customers as accounts (§7).

## Files

| File | What it is |
| --- | --- |
| `AccountCard.tsx` | Satisfaction is out of ten; the colour is the reading, not the number. |
| `BookAside.tsx` | The book of business beside the accounts (§7): how many accounts sit in each segment, and where they are in their lifecycle — each row a filter, so the reader goes from "most of the book is SMB" to those accounts in… |
| `index.tsx` | Customers as accounts (§7). |
| `types.ts` | The fields the account grid asks for, and the row they come back as. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (CustomersPage)`
- `AccountCard.tsx` — `AccountCard`
- `BookAside.tsx` — `BookAside`
- `types.ts` — `COLUMNS`

## Neighbours

Uses: [`src/api/recordsAnalytics`](../../../api/recordsAnalytics/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/records`](../../../components/records/docs.md), [`src/components/recordsAnalytics`](../../../components/recordsAnalytics/docs.md), [`src/entities/EntityChrome`](../../../entities/EntityChrome/docs.md), [`src/entities/list`](../../../entities/list/docs.md), [`src/lib`](../../../lib/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/entities`](../docs.md).
