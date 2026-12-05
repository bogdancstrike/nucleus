# `src/app/navigation` — navigation

The navigation (§1): the menu as data (`navGroups.tsx`), its types, and the helpers that resolve a path against it (`navPaths.ts`).

## Files

| File | What it is |
| --- | --- |
| `index.ts` | The navigation (§1): the menu as data (`navGroups.tsx`), its types, and the helpers that resolve a path against it (`navPaths.ts`). |
| `navGroups.tsx` | The menu, in order: each group and the pages under it (§1). |
| `navPaths.ts` | Flattened, for resolving the selected key and for the command palette. |
| `types.ts` | The navigation, grouped by what somebody came here to do rather than by the data model (§1). |

## Entry points and exports

- `index.ts` — the folder's import: `NAV_GROUPS`, `NAV_ITEMS`, `selectedKeyFor`, `trailFor`
- `navGroups.tsx` — `NAV_GROUPS`
- `navPaths.ts` — `NAV_ITEMS`, `selectedKeyFor`, `trailFor`

## Neighbours

Uses: [`src/components`](../../components/docs.md), [`src/components/icons`](../../components/icons/docs.md).

Used by: [`src/app`](../docs.md), [`src/app/shell`](../shell/docs.md), [`src/components/CommandPalette`](../../components/CommandPalette/docs.md), [`src/pages/OnboardingPage`](../../pages/OnboardingPage/docs.md).

Part of [`src/app`](../docs.md).
