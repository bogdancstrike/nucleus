# `src/components/analysis` — The analysis question bar

The controls that compose a grouped analysis — dataset, measure, grouping, period — as one bar, and the dialog that saves the question (§28, §44).

## Files

| File | What it is |
| --- | --- |
| `MeasureParts.tsx` | The chosen dataset's measurable columns. |
| `QuestionBar.tsx` | The analysis question, as one bar (§28, §44). |
| `QuestionPart.tsx` | What each control is *for*, said on hover rather than permanently. |
| `SaveAnalysisDialog.tsx` | Naming and sharing a saved analysis, in a dialog (§5, §10, §28). |

## Tests

`QuestionBar.test.tsx`.

## Entry points and exports

- `MeasureParts.tsx` — `MeasurePart`, `SecondMeasurePart`
- `QuestionBar.tsx` — `QuestionBar`
- `QuestionPart.tsx` — `GUIDANCE`, `Part`
- `SaveAnalysisDialog.tsx` — `SaveAnalysisDialog`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/entities`](../../entities/docs.md), [`src/hooks`](../../hooks/docs.md).

Used by: [`src/pages/ChartBuilderPage`](../../pages/ChartBuilderPage/docs.md), [`src/pages/ChartBuilderPage/parts`](../../pages/ChartBuilderPage/parts/docs.md).

Part of [`src/components`](../docs.md).
