# `src/pages/admin/QualityPage` — QualityPage

Data quality — what is wrong with the records, and where to go and fix it (§65).

## Files

| File | What it is |
| --- | --- |
| `FindingCard.tsx` | One check with something in it: why it matters, what to do, and the rows. |
| `index.tsx` | Data quality — what is wrong with the records, and where to go and fix it (§65). |
| `qualityRank.ts` | Severity → the AntD tag preset that carries it. |
| `QualityReport.tsx` | The failing checks first, then the ones that came back empty — drawn, not omitted. |
| `QualityTotals.tsx` | The four headline numbers over every dataset. |

## Entry points and exports

- `index.tsx` — the folder's import: `ranked`, `summarise`, `default (QualityPage)`
- `FindingCard.tsx` — `FindingCard`
- `qualityRank.ts` — `SEVERITY_TONE`, `ranked`, `summarise`
- `QualityReport.tsx` — `QualityReport`
- `QualityTotals.tsx` — `QualityTotals`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/entities`](../../../entities/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
