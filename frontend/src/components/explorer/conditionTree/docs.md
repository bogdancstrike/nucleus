# `src/components/explorer/conditionTree` — conditionTree

Edits on a condition tree, by node id, as plain JSON.

## Files

| File | What it is |
| --- | --- |
| `edit.ts` | The tree with ids on every node and `children1` as an id-keyed map. |
| `index.ts` | Edits on a condition tree, by node id, as plain JSON. |
| `read.ts` | Builder operators that take no value at all. |
| `reducer.ts` | Every edit the condition builder makes, as an action on the tree. |
| `words.ts` | The words an operator is read as in the builder. |

## Entry points and exports

- `index.ts` — the folder's import: `* from ./read`, `* from ./edit`, `* from ./words`, `conditionReducer`
- `edit.ts` — `newId`, `newRule`, `newGroup`, `asMap`, `normalise`, `mapNode`, `removeNode`, `appendChild`…
- `read.ts` — `NO_VALUE`, `MULTI_VALUE`, `isGroup`, `children`, `conjunctionOf`, `isNot`, `ruleParts`, `blank`…
- `reducer.ts` — `conditionReducer`
- `words.ts` — `operatorWords`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components/explorer`](../docs.md).

Used by: [`src/components/explorer`](../docs.md), [`src/components/explorer/ConditionBuilder`](../ConditionBuilder/docs.md), [`src/pages/DataExplorerPage`](../../../pages/DataExplorerPage/docs.md).

Part of [`src/components/explorer`](../docs.md).
