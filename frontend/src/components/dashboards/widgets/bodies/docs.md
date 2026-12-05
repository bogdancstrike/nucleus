# `src/components/dashboards/widgets/bodies` — Data widget bodies

One body per data widget kind, each reading the endpoint that owns its question: metrics, charts, rows, saved searches and reports, maps, activity and alerts.

## Files

| File | What it is |
| --- | --- |
| `ActivityBody.tsx` | The activity feed, from the same summary the home page reads. |
| `AlertsBody.tsx` | The alert strip the home dashboard already computes. |
| `ChartBody.tsx` | A grouped analysis, drawn by the renderer every chart in the product uses. |
| `MapBody.tsx` | Records on a map, from the endpoint `/maps` reads. |
| `MetricBody.tsx` | A headline number from the dataset's own declared metrics. |
| `MetricStripBody.tsx` | Every number a dataset declares about itself, the way `/analytics` opens. |
| `ReportBody.tsx` | A saved report, drawn as the report itself says it should be. |
| `RowsBody.tsx` | The newest few records of a dataset, as a list or as a table. |
| `SearchBody.tsx` | A saved search, answered here. |

## Entry points and exports

- `ActivityBody.tsx` — `ActivityBody`
- `AlertsBody.tsx` — `AlertsBody`
- `ChartBody.tsx` — `ChartBody`
- `MapBody.tsx` — `MapBody`
- `MetricBody.tsx` — `MetricBody`
- `MetricStripBody.tsx` — `MetricStripBody`
- `ReportBody.tsx` — `ReportBody`
- `RowsBody.tsx` — `RowsBody`
- `SearchBody.tsx` — `SearchBody`

## Neighbours

Uses: [`src/api`](../../../../api/docs.md), [`src/components`](../../../docs.md), [`src/components/charts`](../../../charts/docs.md), [`src/components/dashboards/widgets`](../docs.md), [`src/components/maps`](../../../maps/docs.md), [`src/entities/EntityChrome`](../../../../entities/EntityChrome/docs.md), [`src/lib`](../../../../lib/docs.md).

Used by: [`src/components/dashboards/widgets`](../docs.md).

Part of [`src/components/dashboards/widgets`](../docs.md).
