# `src/components/charts/kinds` — kinds

The chart-kind registry: which builder draws each kind (§28, §44).

## Files

| File | What it is |
| --- | --- |
| `bars.ts` | One bar's colour, as the canvas draws a single series: the first (largest) bar in the accent and the rest in a lighter step of it — one hue, so the eye compares lengths rather than reading a rainbow as categories. |
| `funnel.ts` | Exports `funnel`. |
| `gauge.ts` | Exports `gauge`. |
| `heatmap.ts` | Two dimensions and a count, as a grid. |
| `index.ts` | The chart-kind registry: which builder draws each kind (§28, §44). |
| `multiLine.ts` | Several series over time, as lines or as a filled stack. |
| `pie.ts` | A donut, with the total in the hole. |
| `radar.ts` | Shared count scale keeps the radar's axes comparable. |
| `scatter.ts` | Two measures against each other, one point per record. |
| `shared.ts` | What every chart builder shares: the themed base's type, the axis helpers and the compact number format. |
| `timeSeries.ts` | Exports `timeSeries`. |
| `treemap.ts` | Budget belongs to a project within a health group; both levels retain totals. |

## Entry points and exports

- `index.ts` — the folder's import: `CHART_BUILDERS`
- `bars.ts` — `bars`, `stacked`
- `funnel.ts` — `funnel`
- `gauge.ts` — `gauge`
- `heatmap.ts` — `heatmap`
- `multiLine.ts` — `multiLine`
- `pie.ts` — `pie`
- `radar.ts` — `radar`
- `scatter.ts` — `scatter`
- `shared.ts` — `compactNumber`, `groupsOf`, `categoriesOf`, `labelFor`, `table`
- `timeSeries.ts` — `timeSeries`
- `treemap.ts` — `treemap`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/components/charts`](../docs.md).

Part of [`src/components/charts`](../docs.md).
