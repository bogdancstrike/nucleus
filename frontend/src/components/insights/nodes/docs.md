# `src/components/insights/nodes` — Insight node components

One component per insight node type — KPI, chart, comparison, table, list, rankings, map, progress, timeline, scalars — with the chart option builders.

## Files

| File | What it is |
| --- | --- |
| `Chart.tsx` | Exports `Chart`. |
| `chartKinds.ts` | ECharts options for the charts beyond bar/line/area/pie (§43) |
| `chartOption.ts` | Exports `chartOption`. |
| `Comparison.tsx` | Exports `Comparison`. |
| `DataList.tsx` | Exports `DataList`. |
| `DataTable.tsx` | Exports `DataTable`. |
| `Kpi.tsx` | Exports `Kpi`. |
| `MapBlock.tsx` | The `map` node: pins numbered by rank (largest first, as the server sorts them), and beside the map the top places with their values — a map alone cannot be read for "how much" |
| `PlaceMap.tsx` | Places on a real map (Leaflet over OpenStreetMap tiles) |
| `ProgressBlock.tsx` | Exports `ProgressBlock`. |
| `Rankings.tsx` | Ranked categories, first place marked |
| `Scalars.tsx` | A dial for a share of a known total; a bullet for actual against target |
| `TimelineBlock.tsx` | Exports `TimelineBlock`. |

## Entry points and exports

- `Chart.tsx` — `Chart`
- `chartKinds.ts` — `extraChartOption`
- `chartOption.ts` — `chartOption`
- `Comparison.tsx` — `Comparison`
- `DataList.tsx` — `DataList`
- `DataTable.tsx` — `DataTable`
- `Kpi.tsx` — `Kpi`
- `MapBlock.tsx` — `MapBlock`
- `PlaceMap.tsx` — `TILES`, `ATTRIBUTION`, `validPins`, `PlaceMap`
- `ProgressBlock.tsx` — `ProgressBlock`
- `Rankings.tsx` — `Ranking`, `StepsBlock`
- `Scalars.tsx` — `GaugeBlock`, `Sparkline`
- `TimelineBlock.tsx` — `TimelineBlock`

## Neighbours

Uses: [`src/components`](../../docs.md), [`src/components/insights`](../docs.md), [`src/settings`](../../../settings/docs.md), [`src/styles`](../../../styles/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/components/genui/media`](../../genui/media/docs.md), [`src/components/insights`](../docs.md).

Part of [`src/components/insights`](../docs.md).
