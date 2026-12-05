# `src/components/workflows/NodeInspector` — NodeInspector

The selected step, edited (§49).

## Files

| File | What it is |
| --- | --- |
| `actionEditors.tsx` | The settings of each action kind — a registry from kind to editor, the inspector's half of the node-type registry in `graph/nodeTypes.ts`. |
| `Field.tsx` | A one-line text setting, with the placeholders the wording may use. |
| `index.tsx` | The selected step, edited (§49). |
| `NextSteps.tsx` | One picker per output: everything the canvas does by dragging a wire, without a pointer. |
| `TriggerFields.tsx` | What starts the workflow: the event, the dataset, and the event's own settings. |
| `types.ts` | What every step editor is handed: the step's data, the setter, and the catalogues it picks from. |

## Entry points and exports

- `index.tsx` — the folder's import: `NodeInspector`
- `actionEditors.tsx` — `ACTION_EDITORS`, `ActionFields`
- `Field.tsx` — `Field`, `TextField`
- `NextSteps.tsx` — `NextSteps`
- `TriggerFields.tsx` — `TriggerFields`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/components/explorer`](../../explorer/docs.md), [`src/components/workflows/graph`](../graph/docs.md).

Used by: [`src/pages/WorkflowCanvasPage`](../../../pages/WorkflowCanvasPage/docs.md).

Part of [`src/components/workflows`](../docs.md).
