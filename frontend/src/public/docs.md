# `src/public` — Public pages

Pages outside the signed-in app: a dashboard shared by link, and the entry that reads its token from the address.

## Files

| File | What it is |
| --- | --- |
| `publicDashboardEntry.tsx` | `/share/dashboards/<token>` → the token, or null for any other address. |

## Folders

- [`src/public/PublicDashboardPage`](PublicDashboardPage/docs.md) — PublicDashboardPage

## Entry points and exports

- `publicDashboardEntry.tsx` — `sharedDashboardToken`, `mountPublicDashboard`

## Neighbours

Uses: [`src/styles`](../styles/docs.md), [`src/theme`](../theme/docs.md).

Used by: [`src`](../docs.md).

Part of [`src`](../docs.md).
