# `src/pages/FavoritesPage` — FavoritesPage

`/favorites` — the things you kept, and the things you happened to visit (§38, §39).

## Files

| File | What it is |
| --- | --- |
| `BookmarksCard.tsx` | The bookmarks, by kind, in the reader's own order. |
| `favorites.ts` | What a resource type is called in a sentence. |
| `index.tsx` | `/favorites` — the things you kept, and the things you happened to visit (§38, §39). |
| `KindPill.tsx` | A record type as a soft pill with a dot — the design's "Type" cell. |
| `RecentsCard.tsx` | What the reader opened lately, with a star to keep it. |
| `useFavoritesPage.tsx` | Favourites' state: the bookmarks and the recent visits, the kind filter, and removing, reordering, starring and clearing. |

## Entry points and exports

- `index.tsx` — the folder's import: `capacityNote`, `kindLabel`, `movedOrder`, `default (FavoritesPage)`
- `BookmarksCard.tsx` — `BookmarksCard`
- `favorites.ts` — `kindLabel`, `movedOrder`, `capacityNote`
- `KindPill.tsx` — `KindPill`
- `RecentsCard.tsx` — `RecentsCard`
- `useFavoritesPage.tsx` — `useFavoritesPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/framework`](../../framework/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
