# `src/pages/WorkflowCanvasPage` — WorkflowCanvasPage

`/workflows/:ruleId/canvas` — an automation as a node graph (§49).

## Files

| File | What it is |
| --- | --- |
| `CanvasActions.tsx` | Live or paused, discard the draft, and publish. |
| `canvasOverlays.ts` | What a test-run step state looks like on its node. |
| `index.tsx` | `/workflows/:ruleId/canvas` — an automation as a node graph (§49). |
| `palette.ts` | The steps the palette offers: the two logic steps, then the catalogue's actions and flow steps. |
| `StageBars.tsx` | Edit, test or history; adding a step on a narrow screen; tidying; and whether the draft is saved. |
| `StepPalette.tsx` | The steps, grouped, to drag onto the canvas or click to add after the selected one. |
| `useWorkflowCanvasPage.ts` | The canvas page's state: the draft, the catalogues, the mode, the selection, and adding a step. |
| `useWorkflowDraft.ts` | The workflow's draft: loaded once, then the canvas's own state is the truth. |
| `useWorkflowTest.ts` | Test mode: a sample record to search for, and the dry run that walks it through the draft. |
| `WorkflowPanel.tsx` | With no step selected: the workflow's name, a test's path, what to fix, its webhook and its versions. |

## Entry points and exports

- `index.tsx` — the folder's import: `historyOverlay`, `problemsByNode`, `traceOverlay`, `withCanvas`, `default (WorkflowCanvasPage)`
- `CanvasActions.tsx` — `CanvasActions`
- `canvasOverlays.ts` — `TRACE_TONE`, `historyOverlay`, `traceOverlay`, `withCanvas`, `problemsByNode`
- `palette.ts` — `buildPalette`
- `StageBars.tsx` — `StageToolbar`, `TestBar`
- `StepPalette.tsx` — `StepPalette`
- `useWorkflowCanvasPage.ts` — `useWorkflowCanvasPage`
- `useWorkflowDraft.ts` — `useWorkflowDraft`
- `useWorkflowTest.ts` — `useWorkflowTest`
- `WorkflowPanel.tsx` — `WorkflowPanel`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/ProblemPage`](../../components/ProblemPage/docs.md), [`src/components/workflows/NodeInspector`](../../components/workflows/NodeInspector/docs.md), [`src/components/workflows/WorkflowCanvas`](../../components/workflows/WorkflowCanvas/docs.md), [`src/components/workflows/graph`](../../components/workflows/graph/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
