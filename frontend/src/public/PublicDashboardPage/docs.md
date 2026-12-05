# `src/public/PublicDashboardPage` — PublicDashboardPage

A dashboard shared by link (§25): `/share/dashboards/<token>`, outside the signed-in application — no navigation, no session. Glass panels on the product's ground, every widget already answered by the server.

## Files

| File | What it is |
| --- | --- |
| `access.ts` | The origin of the page framing this one, when it is framed. |
| `index.tsx` | A dashboard shared by link (§25): `/share/dashboards/<token>`, outside the signed-in application — no navigation, no session. |
| `LockForm.tsx` | A protected dashboard asks for its password. |
| `usePublicDashboard.ts` | Loading the shared dashboard, and unlocking it with a password when it asks for one. |
| `WidgetData.tsx` | One shared widget's data, drawn by the kind of payload the server sent — a registry from payload type to renderer. |

## Entry points and exports

- `index.tsx` — the folder's import: `embeddingOrigin`, `PublicDashboardPage`
- `access.ts` — `GRANT_KEY`, `storedGrant`, `embeddingOrigin`, `failure`
- `LockForm.tsx` — `LockForm`
- `usePublicDashboard.ts` — `usePublicDashboard`
- `WidgetData.tsx` — `WidgetData`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/api/recordsAnalytics`](../../api/recordsAnalytics/docs.md), [`src/components`](../../components/docs.md), [`src/components/charts`](../../components/charts/docs.md), [`src/entities/EntityChrome`](../../entities/EntityChrome/docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/public`](../docs.md).

Part of [`src/public`](../docs.md).
