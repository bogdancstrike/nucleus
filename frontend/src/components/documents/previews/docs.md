# `src/components/documents/previews` — Report document block previews

The block registry and one preview per data block kind (chart, metrics, report, table), sharing the export handle and unfinished/refused states.

## Files

| File | What it is |
| --- | --- |
| `ChartBlock.tsx` | A chart the block composed itself. |
| `MetricsBlock.tsx` | A dataset's own declared headline numbers, as a strip. |
| `registry.tsx` | The report-document block registry: how each block kind previews (§28). |
| `ReportBlock.tsx` | A saved report, drawn the way the report itself says it should be. |
| `shared.tsx` | What every data block's preview shares: the chart handle the export reads, and the unfinished and refused states. |
| `TableBlock.tsx` | Rows of a dataset, through the query every list in the product uses. |

## Entry points and exports

- `ChartBlock.tsx` — `ChartBlock`
- `MetricsBlock.tsx` — `MetricsBlock`
- `registry.tsx` — `BLOCK_PREVIEWS`
- `ReportBlock.tsx` — `ReportBlock`
- `shared.tsx` — `PREVIEW_ROWS`, `Unfinished`, `Refused`
- `TableBlock.tsx` — `TableBlock`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/components/charts`](../../charts/docs.md), [`src/entities/EntityChrome`](../../../entities/EntityChrome/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/documents`](../docs.md).

Part of [`src/components/documents`](../docs.md).
