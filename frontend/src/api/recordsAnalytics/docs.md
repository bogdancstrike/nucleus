# `src/api/recordsAnalytics` — recordsAnalytics

Records & analytics (§12, §13, §17, §18, §22, §25): customer health, contracts and renewals, record version history, metric anomaly watches and public dashboard links. One entry point because the six share types (a health band rides on a contract, a contract has versions) and one prefix of pages; each surface lives in its own module beside this one.

## Files

| File | What it is |
| --- | --- |
| `alerts.ts` | Metric anomaly watches (§22): watches, their points and the anomalies they raise. |
| `contracts.ts` | Contracts and renewals (§13): the board, list, forecast, calendar and files. |
| `format.ts` | Formatting shared by the records-analytics pages. |
| `grid.ts` | The bulk-edit grid (§18): many rows, each with its own changes. |
| `health.ts` | Customer health (§12): the portfolio, one customer's score and the scoring model. |
| `index.ts` | Records & analytics (§12, §13, §17, §18, §22, §25): customer health, contracts and renewals, record version history, metric anomaly watches and public dashboard links. |
| `links.ts` | Public dashboard links (§25): the owner's side and the anonymous viewer's side. |
| `versions.ts` | Record version history (§17): the versions of one record and restoring one. |

## Entry points and exports

- `index.ts` — the folder's import: `* from ./health`, `* from ./contracts`, `* from ./versions`, `* from ./alerts`, `* from ./links`, `* from ./grid`, `* from ./format`
- `alerts.ts` — `mayActOnWatch`, `alertsApi`
- `contracts.ts` — `contractsApi`, `STAGE_ORDER`, `STAGE_LABEL`
- `format.ts` — `money`
- `grid.ts` — `gridApi`
- `health.ts` — `healthApi`, `BAND_LABEL`
- `links.ts` — `linksApi`, `publicApi`
- `versions.ts` — `versionsApi`

## Neighbours

Uses: [`src`](../../docs.md), [`src/api`](../docs.md), [`src/framework/display`](../../framework/display/docs.md).

Used by: [`src/components/recordsAnalytics`](../../components/recordsAnalytics/docs.md), [`src/components/recordsAnalytics/ContractForm`](../../components/recordsAnalytics/ContractForm/docs.md), [`src/components/recordsAnalytics/RecordGrid`](../../components/recordsAnalytics/RecordGrid/docs.md), [`src/components/recordsAnalytics/VersionHistory`](../../components/recordsAnalytics/VersionHistory/docs.md), [`src/pages/entities/CustomersPage`](../../pages/entities/CustomersPage/docs.md), [`src/pages/recordsAnalytics`](../../pages/recordsAnalytics/docs.md), [`src/pages/recordsAnalytics/ContractDetailPage`](../../pages/recordsAnalytics/ContractDetailPage/docs.md), [`src/pages/recordsAnalytics/ContractsPage`](../../pages/recordsAnalytics/ContractsPage/docs.md), [`src/pages/recordsAnalytics/CustomerHealthPage`](../../pages/recordsAnalytics/CustomerHealthPage/docs.md), [`src/public/PublicDashboardPage`](../../public/PublicDashboardPage/docs.md), [`src/test/handlers`](../../test/handlers/docs.md).

Part of [`src/api`](../docs.md).
