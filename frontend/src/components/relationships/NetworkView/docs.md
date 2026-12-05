# `src/components/relationships/NetworkView` — NetworkView

Community analysis over the record graph (§50).

## Files

| File | What it is |
| --- | --- |
| `ChosenRecord.tsx` | The record the reader clicked, with the two things they can do with it |
| `Clusters.tsx` | The clusters, named, with what each is made of and how many links leave it; a row lights it on the graph |
| `describe.ts` | One sentence describing the whole picture, for a reader who cannot see it |
| `index.tsx` | Community analysis over the record graph (§50) |
| `NetworkError.tsx` | Exports `NetworkError`. |
| `useGraphExtras.ts` | What the reader added from the menu: a record's neighbours brought in (`/api/relationships/expand`) and the shortest path between two records, spotlit (`/api/relationships/path`) |
| `useNodeActions.tsx` | What a record in the community graph offers on its card and right-click menu: explore it, open it, bring in its neighbours, find a path, highlight its cluster |

## Entry points and exports

- `index.tsx` — the folder's import: `NetworkView`
- `ChosenRecord.tsx` — `ChosenRecord`
- `Clusters.tsx` — `Clusters`
- `describe.ts` — `describe`
- `NetworkError.tsx` — `NetworkError`
- `useGraphExtras.ts` — `useGraphExtras`
- `useNodeActions.tsx` — `useNodeActions`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/components/feedback`](../../feedback/docs.md), [`src/components/graph/ForceGraph`](../../graph/ForceGraph/docs.md), [`src/lib`](../../../lib/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/pages/RelationshipExplorerPage`](../../../pages/RelationshipExplorerPage/docs.md).

Part of [`src/components/relationships`](../docs.md).
