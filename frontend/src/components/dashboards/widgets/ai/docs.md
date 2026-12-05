# `src/components/dashboards/widgets/ai` — AI widgets

The AI widget kinds (§41): a briefing over the facts the other widgets drew, a chart composed once from a description, and an ask box answered in place.

## Files

| File | What it is |
| --- | --- |
| `AiChartBody.tsx` | AI chart: an OpenUI program the assistant composed once from a description. |
| `AskBody.tsx` | Ask the assistant: a question box answered in place, in Data mode (it reads the records this reader may read), with rich answers. |
| `BriefBody.tsx` | AI briefing: what the other widgets on this dashboard show, said in a few lines. |
| `facts.ts` | What the AI briefing reads: the numbers the other widgets already drew. |

## Tests

`AiWidgets.test.tsx`.

## Entry points and exports

- `AiChartBody.tsx` — `AiChartBody`
- `AskBody.tsx` — `AskBody`
- `BriefBody.tsx` — `BriefBody`
- `facts.ts` — `widgetFacts`

## Neighbours

Uses: [`src/api`](../../../../api/docs.md), [`src/components`](../../../docs.md), [`src/components/assistant`](../../../assistant/docs.md), [`src/components/dashboards/widgets`](../docs.md), [`src/components/genui`](../../../genui/docs.md), [`src/lib`](../../../../lib/docs.md), [`src/styles`](../../../../styles/docs.md).

Used by: [`src/components/dashboards/widgets`](../docs.md).

Part of [`src/components/dashboards/widgets`](../docs.md).
