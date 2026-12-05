# `src/components/dashboards/kinds` — kinds

What each widget kind is, in one place (§45).

## Files

| File | What it is |
| --- | --- |
| `ai.tsx` | The AI kinds (§41): the assistant on the grid. |
| `charts.tsx` | The chart kinds: a shape, from a dataset the reader may read. |
| `index.ts` | What each widget kind is, in one place (§45). |
| `modules.tsx` | The module kinds: a page of the product, in miniature. |
| `numbers.tsx` | The number kinds: one figure, read at a glance. |
| `records.tsx` | The record kinds: the rows themselves, a few at a time. |
| `saved.tsx` | The saved kinds: something the reader already made, drawn as they left it. |
| `spec.ts` | What a widget kind is: its families and the facts every surface needs about one. |

## Entry points and exports

- `index.ts` — the folder's import: `FAMILY_LABELS`, `KIND_FAMILIES`, `KINDS`, `KIND_ORDER`, `kindFlag`, `kindsOf`
- `ai.tsx` — `AI_KINDS`
- `charts.tsx` — `CHART_KINDS`
- `modules.tsx` — `MODULE_KINDS`
- `numbers.tsx` — `NUMBER_KINDS`
- `records.tsx` — `RECORD_KINDS`
- `saved.tsx` — `SAVED_KINDS`
- `spec.ts` — `KIND_FAMILIES`, `FAMILY_LABELS`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/settings`](../../../settings/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/components/dashboards`](../docs.md), [`src/components/dashboards/widgets/modal`](../widgets/modal/docs.md), [`src/components/dashboards/wizard`](../wizard/docs.md).

Part of [`src/components/dashboards`](../docs.md).
