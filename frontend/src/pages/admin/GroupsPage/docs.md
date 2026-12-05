# `src/pages/admin/GroupsPage` — GroupsPage

`/admin/groups` — sets of people, and what being in one adds (§11).

## Files

| File | What it is |
| --- | --- |
| `groupColumns.tsx` | The same row as a card on a phone. |
| `groupCopy.ts` | How many grants a row names before it starts counting them. |
| `GroupDrawer.tsx` | One group: who is in it and what it adds, each on its own privilege. |
| `GroupGrants.tsx` | What being in the group adds; editable with `roles.manage`. |
| `GroupMembers.tsx` | Who is in the group; editable with `users.manage`. |
| `index.tsx` | `/admin/groups` — sets of people, and what being in one adds (§11). |
| `NewGroupModal.tsx` | Name a new group; it starts granting nothing. |
| `useGroupsPage.ts` | The groups page's address, reads and the one removal it starts. |

## Entry points and exports

- `index.tsx` — the folder's import: `grantSummary`, `removalCost`, `default (GroupsPage)`
- `groupColumns.tsx` — `groupColumns`, `groupCard`
- `groupCopy.ts` — `grantSummary`, `removalCost`
- `GroupDrawer.tsx` — `GroupDrawer`
- `GroupGrants.tsx` — `GroupGrants`
- `GroupMembers.tsx` — `GroupMembers`
- `NewGroupModal.tsx` — `NewGroupModal`
- `useGroupsPage.ts` — `useGroupsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/listing`](../../../components/listing/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
