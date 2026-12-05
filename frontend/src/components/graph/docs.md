# `src/components/graph` — Force graphs

Records and entity types as graphs (§50); the drawing is in `ForceGraph/`, the tools around it in `GraphWorkbench/`.

## Files

| File | What it is |
| --- | --- |
| `EgoGraph.tsx` | One record and everything around it, as a force graph (§50) |
| `EntityGraph.tsx` | The platform's entity types and how they link, as a force graph (§50) |

## Folders

- [`src/components/graph/ForceGraph`](ForceGraph/docs.md) — ForceGraph
- [`src/components/graph/GraphWorkbench`](GraphWorkbench/docs.md) — the toolbar, menus, settings and card around a graph

## Entry points and exports

- `EgoGraph.tsx` — `EgoGraph`
- `EntityGraph.tsx` — `EntityGraph`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/components/explorer`](../explorer/docs.md), [`src/components/relationships/ConnectionMapView`](../relationships/ConnectionMapView/docs.md), [`src/pages/RelationshipExplorerPage`](../../pages/RelationshipExplorerPage/docs.md).

Part of [`src/components`](../docs.md).
