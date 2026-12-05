# `src/pages/entities/TicketConsolePage` — TicketConsolePage

`/tickets/:id` — a support console, not a record with its columns stacked (§8, §36, §48).

## Files

| File | What it is |
| --- | --- |
| `AccountCard.tsx` | The account's history is a filter, not an embedded list: the newest few of its other tickets, and a link to the rest. |
| `FilingCard.tsx` | The filing. |
| `HandlingCard.tsx` | One moment in the handling of a ticket: when it happened, and how long after the one before it. |
| `index.tsx` | `/tickets/:id` — a support console, not a record with its columns stacked (§8, §36, §48). |
| `SlaBanner.tsx` | The domain's word for severity, in AntD's vocabulary. |
| `useTicketAccount.ts` | The fields the account panel reads of a sibling ticket. |
| `words.ts` | How the console says counts and enums. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (TicketConsolePage)`
- `AccountCard.tsx` — `AccountCard`
- `FilingCard.tsx` — `FilingCard`
- `HandlingCard.tsx` — `HandlingCard`
- `SlaBanner.tsx` — `SlaBanner`
- `useTicketAccount.ts` — `SIBLING_COLUMNS`, `useTicketAccount`
- `words.ts` — `formatCount`, `titleCase`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/audit`](../../../components/audit/docs.md), [`src/components/comments`](../../../components/comments/docs.md), [`src/components/decisions`](../../../components/decisions/docs.md), [`src/components/records`](../../../components/records/docs.md), [`src/components/recordsAnalytics/VersionHistory`](../../../components/recordsAnalytics/VersionHistory/docs.md), [`src/entities`](../../../entities/docs.md), [`src/entities/detail`](../../../entities/detail/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/entities`](../docs.md).
