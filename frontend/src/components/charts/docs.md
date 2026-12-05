# `src/components/charts` — Charts

Every chart in the product is drawn through here: the ECharts option builders per kind, what each kind needs, the lossless table/CSV projection, a standalone preview and the kind picker strip.

## Files

| File | What it is |
| --- | --- |
| `ChartKindStrip.tsx` | How shall this be drawn — as a strip of icons in the chart's own header. |
| `ChartPreview.tsx` | A chart on its own, in a theme it is told to use. |
| `data.ts` | Lossless table/CSV projection shared by all chart kinds. |
| `options.ts` | ECharts options, one builder per chart kind (§28, §44). |
| `shapes.ts` | What each chart kind *needs*, declared beside the renderer that needs it (§28, §44). |

## Folders

- [`src/components/charts/kinds`](kinds/docs.md) — kinds

## Tests

`ChartPreview.test.tsx`, `data.test.ts`, `options.test.ts`, `shapes.test.ts`.

## Entry points and exports

- `ChartKindStrip.tsx` — `ChartKindStrip`
- `ChartPreview.tsx` — `ChartPreview`
- `data.ts` — `chartColumns`, `chartCsv`
- `options.ts` — `compactNumber`, `buildOption`
- `shapes.ts` — `CHART_SHAPES`, `shapeFor`, `missingFor`, `fittingShapes`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/components`](../docs.md), [`src/components/dashboards/widgets/bodies`](../dashboards/widgets/bodies/docs.md), [`src/components/documents/previews`](../documents/previews/docs.md), [`src/components/maps`](../maps/docs.md), [`src/pages/ChartBuilderPage`](../../pages/ChartBuilderPage/docs.md), [`src/pages/ChartBuilderPage/parts`](../../pages/ChartBuilderPage/parts/docs.md), [`src/pages/ReportBuilderPage/parts`](../../pages/ReportBuilderPage/parts/docs.md), [`src/pages/showcase/docs/demos`](../../pages/showcase/docs/demos/docs.md), [`src/public/PublicDashboardPage`](../../public/PublicDashboardPage/docs.md).

Part of [`src/components`](../docs.md).
