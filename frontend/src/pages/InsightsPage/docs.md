# `src/pages/InsightsPage` — /ai/insights — insights

Asking for and reading insights (§43): `useInsightsPage` reads and derives, `model.tsx` holds scopes, `parts/` the ask box, gallery and panel.

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | Default export `InsightsPage`. |
| `model.tsx` | The insights page's scopes. |
| `useInsightsPage.tsx` | What the page reads, what it keeps in the address, and what it derives. |

## Folders

- [`src/pages/InsightsPage/parts`](parts/docs.md) — Insights page sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (InsightsPage)`
- `model.tsx` — `SCOPE`, `SOURCE`
- `useInsightsPage.tsx` — `useInsightsPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/dashboards`](../../components/dashboards/docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
