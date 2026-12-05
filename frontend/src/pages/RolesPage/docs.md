# `src/pages/RolesPage` — RolesPage

The permission matrix (§13).

## Files

| File | What it is |
| --- | --- |
| `CustomRoles.tsx` | The roles this installation added, with the one destructive control on the page. |
| `index.tsx` | The permission matrix (§13). |
| `matrix.ts` | Permissions that may not be taken from your own role; the server agrees. |
| `matrixColumns.tsx` | The permission column, then one column per role. |
| `RoleActions.tsx` | New role, discard the staged changes, and apply them — confirmed, with their size. |
| `useRolesPage.ts` | The matrix, the staged toggles (§73: a permission change is seen whole, then confirmed), the folded groups, and saving or removing roles. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (RolesPage)`
- `CustomRoles.tsx` — `CustomRoles`
- `matrix.ts` — `cellKey`, `SELF_LOCKOUT_GUARD`, `buildRows`, `pendingChanges`, `pendingCount`
- `matrixColumns.tsx` — `matrixColumns`
- `RoleActions.tsx` — `RoleActions`
- `useRolesPage.ts` — `useRolesPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/feedback`](../../components/feedback/docs.md), [`src/components/listing`](../../components/listing/docs.md), [`src/components/roles/NewRoleModal`](../../components/roles/NewRoleModal/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../OnboardingPage/previews/docs.md).

Part of [`src/pages`](../docs.md).
