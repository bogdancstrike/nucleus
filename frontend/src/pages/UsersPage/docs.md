# `src/pages/UsersPage` — UsersPage

The people directory (§12).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | The people directory (§12). |
| `userColumns.tsx` | Who they are, what they may do, whether the account is live, and when it was last used. |
| `UserFilters.tsx` | `SUSPENDED` → "Suspended", for the quick-filter chips. |
| `useUsersPage.ts` | The directory's page, sort and filters in the address, the debounced search, and the read. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (UsersPage)`
- `userColumns.tsx` — `userColumns`, `userCard`
- `UserFilters.tsx` — `UserFilters`, `StatusChips`
- `useUsersPage.ts` — `useUsersPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/feedback`](../../components/feedback/docs.md), [`src/components/listing`](../../components/listing/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
