# `src/pages/ActivityPage` — ActivityPage

`/activity` — what has been going on (§35, §48).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/activity` — what has been going on (§35, §48). |
| `model.tsx` | The activity feed's vocabulary and helpers: periods, kind colours, the period summary, and a row of the feed. |
| `useActivityPage.ts` | What the page reads, what it keeps in the address, and what it derives. |

## Folders

- [`src/pages/ActivityPage/parts`](parts/docs.md) — Activity page sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (ActivityPage)`
- `model.tsx` — `PERIODS`, `KIND_COLOUR`, `summarise`, `FeedRow`, `actionWords`
- `useActivityPage.ts` — `useActivityPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../OnboardingPage/previews/docs.md).

Part of [`src/pages`](../docs.md).
