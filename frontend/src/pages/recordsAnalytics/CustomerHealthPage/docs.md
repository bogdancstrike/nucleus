# `src/pages/recordsAnalytics/CustomerHealthPage` — CustomerHealthPage

Customer health across the book (§12): how the accounts split between healthy, at risk and critical, the shape of the scores, who moved most, who dropped a band lately — and the model behind it all, which an administrator tunes here.

## Files

| File | What it is |
| --- | --- |
| `HealthPanels.tsx` | How the portfolio spreads across the bands — each band a filter — and the score histogram. |
| `index.tsx` | Customer health across the book (§12): how the accounts split between healthy, at risk and critical, the shape of the scores, who moved most, who dropped a band lately — and the model behind it all, which an… |
| `ModelDrawer.tsx` | The weights and thresholds — read by anyone, changed by `health.configure`. |
| `PortfolioRows.tsx` | Exports `Movers`, `PortfolioRow`. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (CustomerHealthPage)`
- `HealthPanels.tsx` — `DistributionPanel`, `BandDrops`
- `ModelDrawer.tsx` — `ModelDrawer`
- `PortfolioRows.tsx` — `Movers`, `PortfolioRow`

## Neighbours

Uses: [`src/api/recordsAnalytics`](../../../api/recordsAnalytics/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/layout`](../../../components/layout/docs.md), [`src/components/recordsAnalytics`](../../../components/recordsAnalytics/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/recordsAnalytics`](../docs.md).
