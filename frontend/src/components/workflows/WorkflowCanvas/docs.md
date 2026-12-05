# `src/components/workflows/WorkflowCanvas` — WorkflowCanvas

The node canvas (§49): pan, zoom, drag steps, drag from an output to connect.

## Files

| File | What it is |
| --- | --- |
| `CanvasControls.tsx` | Present when a connection is selected and may be removed. |
| `CanvasEdges.tsx` | The connections, their port labels and run counts, and the wire being drawn. |
| `CanvasNode.tsx` | One step on the canvas: its icon, title and detail, problems, badges, and output ports. |
| `geometry.ts` | Where a wire leaves a node's output, in graph coordinates. |
| `index.tsx` | The node canvas (§49): pan, zoom, drag steps, drag from an output to connect. |
| `Minimap.tsx` | The same geometry drawn small, with the view's rectangle; a press re-centres the view there. |
| `types.ts` | Per-node badges: counts from run history, or a test run's states. |
| `useCanvasView.ts` | Keep receiving a gesture's moves outside the element; absent in jsdom. |

## Entry points and exports

- `index.tsx` — the folder's import: `DRAG_TYPE`, `WorkflowCanvas`
- `CanvasControls.tsx` — `CanvasControls`
- `CanvasEdges.tsx` — `CanvasEdges`
- `CanvasNode.tsx` — `CanvasNode`
- `geometry.ts` — `anchor`, `input`
- `Minimap.tsx` — `Minimap`
- `types.ts` — `DRAG_TYPE`
- `useCanvasView.ts` — `useCanvasView`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/components/workflows/graph`](../graph/docs.md).

Used by: [`src/pages/OnboardingPage/previews`](../../../pages/OnboardingPage/previews/docs.md), [`src/pages/WorkflowCanvasPage`](../../../pages/WorkflowCanvasPage/docs.md).

Part of [`src/components/workflows`](../docs.md).
