# `src/pages/DocumentsPage/parts` — Documents page sections

The collection picker, a collection row and the chosen collection's detail.

## Files

| File | What it is |
| --- | --- |
| `CollectionDetail.tsx` | The chosen collection — its header, its documents and its questions — or, with none chosen, the library overview |
| `CollectionHeader.tsx` | A collection's name, audience, owner and readiness, with edit and remove for whoever may |
| `CollectionPicker.tsx` | The collections: a select on a phone, a list beside the detail elsewhere |
| `CollectionRow.tsx` | Exports `CollectionRow`. |
| `LibraryOverview.tsx` | What the page is for, in the three steps it takes |

## Entry points and exports

- `CollectionDetail.tsx` — `CollectionDetail`
- `CollectionHeader.tsx` — `CollectionHeader`
- `CollectionPicker.tsx` — `CollectionPicker`
- `CollectionRow.tsx` — `CollectionRow`
- `LibraryOverview.tsx` — `LibraryOverview`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../../components/docs.md), [`src/components/icons`](../../../components/icons/docs.md), [`src/components/knowledge`](../../../components/knowledge/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/DocumentsPage`](../docs.md).

Used by: [`src/pages/DocumentsPage`](../docs.md).

Part of [`src/pages/DocumentsPage`](../docs.md).
