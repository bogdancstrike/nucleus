# `src/components/ProblemPage` — ProblemPage

One surface for every way the platform can fail to show a page (§34).

## Files

| File | What it is |
| --- | --- |
| `artPieces.tsx` | The pieces the problem illustrations are drawn from (see `ProblemArt`). |
| `failureDetail.ts` | A failure, said in one line a person can read. |
| `index.tsx` | One surface for every way the platform can fail to show a page (§34). |
| `parts.tsx` | The correlation id, rendered so it can leave the screen. |
| `ProblemActions.tsx` | Try again when it could help, always a way home, and the kind's own way forward. |
| `ProblemArt.tsx` | The illustration beside each problem page — flat, in the product's palette. |
| `problems.ts` | Every way a page can fail to appear, declared: what happened, what to do next, and whether a retry could help. |
| `ReconnectPanel.tsx` | The live half of "the platform is not answering": what is happening right now, and that nothing is asked of the reader. |
| `useReconnect.ts` | Waiting for the platform to come back, so the reader does not have to. |

## Tests

`Reconnect.test.tsx`.

## Entry points and exports

- `index.tsx` — the folder's import: `ERROR_SLUGS`, `PROBLEMS`, `PROBLEM_KINDS`, `problemFor`, `ProblemPage`
- `artPieces.tsx` — `Gear`, `Cone`, `Warning`, `Screen`
- `failureDetail.ts` — `failureDetail`
- `parts.tsx` — `Reference`, `HomeButton`, `emphasiseLast`, `EYEBROW_CODE`, `EYEBROW`, `STATUS_LINE`, `TONE`
- `ProblemActions.tsx` — `ProblemActions`
- `ProblemArt.tsx` — `ProblemArt`
- `problems.ts` — `PROBLEMS`, `ERROR_SLUGS`, `PROBLEM_KINDS`, `problemFor`
- `ReconnectPanel.tsx` — `ReconnectPanel`
- `useReconnect.ts` — `PING_PATH`, `CYCLE_MS`, `QUIET_MS`, `PING_TIMEOUT_MS`, `useReconnect`

## Neighbours

Uses: [`src`](../../docs.md), [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/components/decisions`](../decisions/docs.md).

Used by: [`src`](../../docs.md), [`src/app`](../../app/docs.md), [`src/app/routes`](../../app/routes/docs.md), [`src/app/shell`](../../app/shell/docs.md), [`src/framework/access`](../../framework/access/docs.md), [`src/pages/WorkflowCanvasPage`](../../pages/WorkflowCanvasPage/docs.md), [`src/pages/admin/MaintenancePage`](../../pages/admin/MaintenancePage/docs.md), [`src/pages/showcase/docs/demos`](../../pages/showcase/docs/demos/docs.md).

Part of [`src/components`](../docs.md).
