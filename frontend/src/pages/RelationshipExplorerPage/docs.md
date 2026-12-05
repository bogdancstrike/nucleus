# `src/pages/RelationshipExplorerPage` — RelationshipExplorerPage

Relationship explorer (§44, §50) — follow a record to the ones around it.

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | Relationship explorer (§44, §50) — follow a record to the ones around it. |
| `RelationList.tsx` | The record's neighbours, grouped by relation — each a step further along the trail. |
| `StartHere.tsx` | The starting point: an analysis, with search over the top of it. |
| `trail.ts` | One step of the exploration: enough to name it and go back to it. |
| `useRelationshipExplorer.tsx` | The explorer's walk: the record in the address and the trail that led to it, its neighbours, and stepping forward and back. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (RelationshipExplorerPage)`
- `RelationList.tsx` — `RelationList`
- `StartHere.tsx` — `StartHere`
- `trail.ts` — `relationColumn`, `parseTrail`
- `useRelationshipExplorer.tsx` — `useRelationshipExplorer`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/explorer`](../../components/explorer/docs.md), [`src/components/graph`](../../components/graph/docs.md), [`src/components/relationships/ConnectionMapView`](../../components/relationships/ConnectionMapView/docs.md), [`src/components/relationships/NetworkView`](../../components/relationships/NetworkView/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
