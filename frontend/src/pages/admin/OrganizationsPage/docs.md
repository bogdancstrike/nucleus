# `src/pages/admin/OrganizationsPage` — OrganizationsPage

`/admin/organizations` — the shape of the company (§42).

## Files

| File | What it is |
| --- | --- |
| `Branch.tsx` | One department and everything under it. |
| `index.tsx` | `/admin/organizations` — the shape of the company (§42). |
| `NewDepartmentModal.tsx` | Where it goes: `parentId` null for the top level; the modal is open while set. |
| `OrgList.tsx` | The tenants, the chosen one pressed. |
| `OrgSummary.tsx` | The tenant's own figures and facts, above its tree. |
| `orgTree.ts` | Every department in a tree, flattened with its depth. |
| `Structure.tsx` | One organisation: its own details, its unplaced people, and its tree. |
| `useOrganizationsPage.ts` | The tenants, the chosen one's tree, and the moves and retirements on it. |

## Entry points and exports

- `index.tsx` — the folder's import: `movableInto`, `peopleLabel`, `default (OrganizationsPage)`
- `Branch.tsx` — `Branch`
- `NewDepartmentModal.tsx` — `NewDepartmentModal`
- `OrgList.tsx` — `OrgList`
- `OrgSummary.tsx` — `OrgSummary`
- `orgTree.ts` — `movableInto`, `peopleLabel`
- `Structure.tsx` — `Structure`
- `useOrganizationsPage.ts` — `useOrganizationsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
