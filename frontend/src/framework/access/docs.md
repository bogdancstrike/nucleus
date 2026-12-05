# `src/framework/access` — Access gates

Permission, role and feature gates for controls and routes: `useAccess`/`useCan`, the gate components and `RouteGuard`.

## Files

| File | What it is |
| --- | --- |
| `gates.tsx` | What to draw instead when the reader may not have it. |
| `RouteGuard.tsx` | A route the reader may only open when they meet `requirement`. |
| `useAccess.ts` | One permission or role, or several. |

## Tests

`access.test.tsx`.

## Entry points and exports

- `gates.tsx` — `Gate`, `RoleRequired`, `PermissionRequired`, `FeatureRequired`
- `RouteGuard.tsx` — `RouteGuard`
- `useAccess.ts` — `asList`, `useCan`, `useRole`, `useFeatureOn`, `useAccessLoading`, `useAccess`

## Neighbours

Uses: [`src/app/routes`](../../app/routes/docs.md), [`src/auth`](../../auth/docs.md), [`src/components/ProblemPage`](../../components/ProblemPage/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/framework`](../docs.md).

Part of [`src/framework`](../docs.md).
