# `src/pages/GlobalSearchPage` — GlobalSearchPage

Global search (§32) — one term, every dataset, ranked against each other.

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | Global search (§32) — one term, every dataset, ranked against each other. |
| `SearchBar.tsx` | The search box and the dataset chips, with the keyboard hint. |
| `searchConsts.ts` | Matches MIN_TERM in services/search.py. |
| `SearchResults.tsx` | The hits, grouped by dataset — the cursor's row marked. |
| `useGlobalSearch.tsx` | Global search's state: the term and dataset filter in the address, the grouped results, and the keyboard cursor that walks them. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (GlobalSearchPage)`
- `SearchBar.tsx` — `SearchBar`
- `searchConsts.ts` — `MIN_TERM`
- `SearchResults.tsx` — `SearchResults`
- `useGlobalSearch.tsx` — `useGlobalSearch`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/explorer`](../../components/explorer/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../OnboardingPage/previews/docs.md).

Part of [`src/pages`](../docs.md).
