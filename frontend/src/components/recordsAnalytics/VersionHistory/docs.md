# `src/components/recordsAnalytics/VersionHistory` — VersionHistory

Record version history with point-in-time restore (§17).

## Files

| File | What it is |
| --- | --- |
| `displayValue.ts` | One field's value in a version, as a person reads it — references by name, enums in words. |
| `index.tsx` | Record version history with point-in-time restore (§17). |
| `useVersionHistory.tsx` | The history's state: which date it is viewed as of, which two versions are compared (A against B), which fields are ticked, and restoring — a whole version or the ticked fields — after a confirmation. |
| `VersionDiff.tsx` | A against B, field by field, with the restore controls for whoever may use them. |
| `VersionList.tsx` | The versions, newest first, with "view as of a date" above them; pressing one makes it A. |

## Entry points and exports

- `index.tsx` — the folder's import: `displayValue`, `VersionHistory`, `VersionHistoryButton`
- `displayValue.ts` — `displayValue`
- `useVersionHistory.tsx` — `useVersionHistory`
- `VersionDiff.tsx` — `VersionDiff`
- `VersionList.tsx` — `VersionList`

## Neighbours

Uses: [`src/api/recordsAnalytics`](../../../api/recordsAnalytics/docs.md), [`src/app`](../../../app/docs.md), [`src/components`](../../docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/settings`](../../../settings/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/pages/EntityDetailPage`](../../../pages/EntityDetailPage/docs.md), [`src/pages/entities/ProjectDeliveryPage`](../../../pages/entities/ProjectDeliveryPage/docs.md), [`src/pages/entities/TaskDetailPage`](../../../pages/entities/TaskDetailPage/docs.md), [`src/pages/entities/TicketConsolePage`](../../../pages/entities/TicketConsolePage/docs.md), [`src/pages/recordsAnalytics/ContractDetailPage`](../../../pages/recordsAnalytics/ContractDetailPage/docs.md).

Part of [`src/components/recordsAnalytics`](../docs.md).
