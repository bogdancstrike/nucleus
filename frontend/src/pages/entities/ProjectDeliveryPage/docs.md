# `src/pages/entities/ProjectDeliveryPage` — ProjectDeliveryPage

`/projects/:id` — a delivery review, not a row with its columns stacked (§8, §44, §48).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/projects/:id` — a delivery review, not a row with its columns stacked (§8, §44, §48). |
| `ProjectWork.tsx` | The soonest few: what, its state, when, how far along. |
| `ReviewPanel.tsx` | The review panel: the fields a delivery review changes, and the dates and money it reads. |
| `StandingCard.tsx` | The verdict's colour — the readable ink, not the fill. |
| `types.ts` | What the project page reads of its own work queue. |
| `useProjectWork.ts` | The project's work, rolled up and soonest-first, and the account it is for. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (ProjectDeliveryPage)`
- `ProjectWork.tsx` — `ProjectWork`
- `ReviewPanel.tsx` — `ReviewPanel`
- `StandingCard.tsx` — `StandingCard`
- `types.ts` — `TASK_COLUMNS`
- `useProjectWork.ts` — `useProjectWork`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/audit`](../../../components/audit/docs.md), [`src/components/comments`](../../../components/comments/docs.md), [`src/components/planning`](../../../components/planning/docs.md), [`src/components/records`](../../../components/records/docs.md), [`src/components/recordsAnalytics/VersionHistory`](../../../components/recordsAnalytics/VersionHistory/docs.md), [`src/entities`](../../../entities/docs.md), [`src/entities/detail`](../../../entities/detail/docs.md), [`src/lib`](../../../lib/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/entities`](../docs.md).
