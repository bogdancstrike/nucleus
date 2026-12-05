# `src/components/workflows/graph` — graph

The canvas's pure half: ports, layout, labels and edits on a workflow graph.

## Files

| File | What it is |
| --- | --- |
| `edits.ts` | Edits on a workflow graph, each returning a new graph, and the rules a connection follows. |
| `geometry.ts` | Where an output sits on its node, relative to the node's top-left. |
| `index.ts` | The canvas's pure half: ports, layout, labels and edits on a workflow graph. |
| `layout.ts` | Layered top-to-bottom layout: each step one row below the deepest step that leads to it, siblings spread around their parents' centre. |
| `nodeTypes.ts` | What each kind of step is: its outputs, its icon, what a fresh one starts with, and how its card summarises it. |

## Entry points and exports

- `index.ts` — the folder's import: `* from ./edits`, `* from ./geometry`, `* from ./layout`, `* from ./nodeTypes`
- `edits.ts` — `nextId`, `addNode`, `removeNode`, `moveNode`, `updateData`, `connectionProblem`, `reaches`, `connect`…
- `geometry.ts` — `NODE_W`, `NODE_H`, `GAP_X`, `GAP_Y`, `portOffset`, `edgePath`, `bounds`, `fitView`…
- `layout.ts` — `autoLayout`, `starterGraph`
- `nodeTypes.ts` — `str`, `ACTION_KINDS`, `portsOf`, `PORT_LABEL`, `blankData`, `iconFor`, `minutesLabel`, `summaryOf`…

## Neighbours

Uses: [`src/api`](../../../api/docs.md).

Used by: [`src/components/workflows/NodeInspector`](../NodeInspector/docs.md), [`src/components/workflows/WorkflowCanvas`](../WorkflowCanvas/docs.md), [`src/pages/WorkflowCanvasPage`](../../../pages/WorkflowCanvasPage/docs.md), [`src/pages/WorkflowsPage`](../../../pages/WorkflowsPage/docs.md).

Part of [`src/components/workflows`](../docs.md).
