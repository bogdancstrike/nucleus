# `src/pages/UserDetailPage` — UserDetailPage

One person (§12).

## Files

| File | What it is |
| --- | --- |
| `AccessTab.tsx` | Why this person can do what they can: role, plus groups, plus the union. |
| `index.tsx` | One person (§12). |
| `ProfileTab.tsx` | Exports `ProfileTab`. |
| `SecurityTab.tsx` | Exports `SecurityTab`. |
| `UserControls.tsx` | Role and status, saved on change for a manager; MFA; and their own profile page. |
| `UserHeader.tsx` | The person, their status, role and MFA, and — where allowed — viewing the platform as them. |
| `useUserDetailPage.ts` | One person: the account, the roles to choose from, changing role or status, and impersonating. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (UserDetailPage)`
- `AccessTab.tsx` — `AccessTab`
- `ProfileTab.tsx` — `ProfileTab`
- `SecurityTab.tsx` — `SecurityTab`
- `UserControls.tsx` — `UserControls`
- `UserHeader.tsx` — `UserHeader`
- `useUserDetailPage.ts` — `useUserDetailPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/audit`](../../components/audit/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
