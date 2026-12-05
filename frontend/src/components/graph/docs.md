# `src/components/graph` — Force graphs

Records and entity types as force-directed graphs (§50); the drawing itself is in `ForceGraph/`.

## Files

| File | What it is |
| --- | --- |
| `EgoGraph.tsx` | One record and everything around it, as a force graph (§50). |
| `EntityGraph.tsx` | The platform's entity types and how they link, as a force graph (§50). |

## Folders

- [`src/components/graph/ForceGraph`](ForceGraph/docs.md) — ForceGraph

## Entry points and exports

- `EgoGraph.tsx` — `EgoGraph`
- `EntityGraph.tsx` — `EntityGraph`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/components/explorer`](../explorer/docs.md), [`src/components/relationships/ConnectionMapView`](../relationships/ConnectionMapView/docs.md), [`src/pages/RelationshipExplorerPage`](../../pages/RelationshipExplorerPage/docs.md).

Part of [`src/components`](../docs.md).
