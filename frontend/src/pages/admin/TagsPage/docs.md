# `src/pages/admin/TagsPage` — TagsPage

The tag vocabulary (§37).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | The tag vocabulary (§37). |
| `tagColumns.tsx` | The vocabulary's columns; the actions only for a reader who may curate it. |
| `TagForm.tsx` | Add or change one tag. |
| `useTagsPage.ts` | The vocabulary, the category in the address, and removing a tag. |
| `vocabulary.ts` | The categories the manager groups by — `services/tags.CATEGORIES`. |

## Entry points and exports

- `index.tsx` — the folder's import: `CATEGORIES`, `summarise`, `default (TagsPage)`
- `tagColumns.tsx` — `tagColumns`, `tagCard`
- `TagForm.tsx` — `TagForm`
- `useTagsPage.ts` — `useTagsPage`
- `vocabulary.ts` — `CATEGORIES`, `summarise`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/listing`](../../../components/listing/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
