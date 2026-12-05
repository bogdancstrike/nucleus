# `src/pages/recordsAnalytics` — Records and analytics pages

Anomaly alerts and a watch's page, record lists as a spreadsheet, and contracts and customer health in their folders.

## Files

| File | What it is |
| --- | --- |
| `AlertsPage.tsx` | Anomaly alerts (§22): the watches — each a metric with its recent shape and status — and the history of everything they flagged. |
| `RecordGridPage.tsx` | A record list as a spreadsheet (§18) — `/customers/grid`, `/tasks/grid`, … The columns are the dataset's editable fields of a kind a cell can hold (text, number, status, yes/no, date); references and read-only fields… |
| `WatchDetailPage.tsx` | One metric watch (§22): the series as the detector sees it — the expected band and every flagged point marked — what it flagged, and the controls: evaluate now, snooze, mute, edit, delete. |

## Folders

- [`src/pages/recordsAnalytics/ContractDetailPage`](ContractDetailPage/docs.md) — ContractDetailPage
- [`src/pages/recordsAnalytics/ContractsPage`](ContractsPage/docs.md) — ContractsPage
- [`src/pages/recordsAnalytics/CustomerHealthPage`](CustomerHealthPage/docs.md) — CustomerHealthPage

## Tests

`AlertsAndSharing.test.tsx`, `ContractsPages.test.tsx`, `HealthAndVersions.test.tsx`.

## Entry points and exports

- `AlertsPage.tsx` — `default (AlertsPage)`
- `RecordGridPage.tsx` — `gridColumns`, `default (RecordGridPage)`
- `WatchDetailPage.tsx` — `default (WatchDetailPage)`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/api/recordsAnalytics`](../../api/recordsAnalytics/docs.md), [`src/app`](../../app/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/layout`](../../components/layout/docs.md), [`src/components/recordsAnalytics`](../../components/recordsAnalytics/docs.md), [`src/components/recordsAnalytics/RecordGrid`](../../components/recordsAnalytics/RecordGrid/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/lib/gridSheet`](../../lib/gridSheet/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
