# `src/components/recordsAnalytics` — Records and analytics

Customer health, metric watches and their previews, public dashboard links, trend charts and shared tiles (§12, §22, §25); contract form, record grid and version history in subfolders.

## Files

| File | What it is |
| --- | --- |
| `CustomerHealthPanel.tsx` | A customer's health (§12) on their own page: the score and band, how it moved, the trend, and — the point of it — *why*: each signal with its weight, its score and the facts that produced it. |
| `parts.tsx` | Small pieces the Records & analytics pages share: the health band pill, a movement figure, a score ring, a KPI tile and an SVG sparkline. |
| `PublicLinksDrawer.tsx` | Publish a dashboard by link (§25): read-only token links with an optional password, an expiry, revoke, a view count, and an iframe snippet for the origins allowed to embed it. |
| `TrendChart.tsx` | One line over time, optionally with an expected band and marked points — the health trend (§12) and a watched metric with its anomalies (§22) are both this picture. |
| `WatchForm.tsx` | Define a metric watch (§22): dataset, measure, filters and granularity; detection method, sensitivity and direction; who is told and how. |
| `watchParts.tsx` | How a metric watch and one of its anomalies read in a row — shared by the alerts page and a watch's own page. |
| `WatchPreview.tsx` | What the detector would flag over the last thirty buckets with the settings as they stand. |

## Folders

- [`src/components/recordsAnalytics/ContractForm`](ContractForm/docs.md) — The contract form (§13), for a new contract and for an edit
- [`src/components/recordsAnalytics/RecordGrid`](RecordGrid/docs.md) — RecordGrid
- [`src/components/recordsAnalytics/VersionHistory`](VersionHistory/docs.md) — VersionHistory

## Tests

`RecordGrid.test.tsx`.

## Entry points and exports

- `CustomerHealthPanel.tsx` — `CustomerHealthPanel`
- `parts.tsx` — `BandPill`, `Delta`, `ScoreRing`, `Kpi`, `Sparkline`, `meterTone`, `PeopleField`
- `PublicLinksDrawer.tsx` — `shareUrl`, `embedSnippet`, `PublicLinksDrawer`, `PublishButton`
- `TrendChart.tsx` — `TrendChart`
- `WatchForm.tsx` — `WatchForm`
- `watchParts.tsx` — `WatchStatus`, `describeWatch`, `AnomalyRow`
- `WatchPreview.tsx` — `useWatchPreview`, `WatchPreview`

## Neighbours

Uses: [`src/api/recordsAnalytics`](../../api/recordsAnalytics/docs.md), [`src/app`](../../app/docs.md), [`src/components`](../docs.md), [`src/components/layout`](../layout/docs.md), [`src/framework`](../../framework/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/styles`](../../styles/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/pages/DashboardsPage/parts`](../../pages/DashboardsPage/parts/docs.md), [`src/pages/EntityDetailPage`](../../pages/EntityDetailPage/docs.md), [`src/pages/entities/CustomersPage`](../../pages/entities/CustomersPage/docs.md), [`src/pages/recordsAnalytics`](../../pages/recordsAnalytics/docs.md), [`src/pages/recordsAnalytics/ContractDetailPage`](../../pages/recordsAnalytics/ContractDetailPage/docs.md), [`src/pages/recordsAnalytics/ContractsPage`](../../pages/recordsAnalytics/ContractsPage/docs.md), [`src/pages/recordsAnalytics/CustomerHealthPage`](../../pages/recordsAnalytics/CustomerHealthPage/docs.md).

Part of [`src/components`](../docs.md).
