# `src/pages/admin/JobsPage` — JobsPage

`/admin/jobs` — what ran, what failed, and what can be tried again (§23).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/admin/jobs` — what ran, what failed, and what can be tried again (§23). |
| `JobAction.tsx` | One control, disabled with its reason rather than hidden. |
| `jobColumns.tsx` | The queue's columns; the controls only for a reader with `jobs.manage`. |
| `JobDetailPane.tsx` | One job in full. |
| `jobFormat.ts` | The three things `jobs.manage` can do to a job. |
| `StatusStrip.tsx` | The whole queue by status. |
| `useJobsPage.ts` | The queue's filters and page in the address, its reads, and the three things done to a job. |

## Entry points and exports

- `index.tsx` — the folder's import: `formatDuration`, `progressLabel`, `toneFor`, `whyNot`, `default (JobsPage)`
- `JobAction.tsx` — `JobAction`
- `jobColumns.tsx` — `jobColumns`, `jobCard`
- `JobDetailPane.tsx` — `JobDetailPane`
- `jobFormat.ts` — `toneFor`, `whyNot`, `progressLabel`, `formatDuration`
- `StatusStrip.tsx` — `StatusStrip`
- `useJobsPage.ts` — `useJobsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/listing`](../../../components/listing/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
