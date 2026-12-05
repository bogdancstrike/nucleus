# `src/components/insights` — Insights

Generated insights (§43): `InsightView` draws a bound spec with the registry's components; `nodes/` holds one component per node type.

## Files

| File | What it is |
| --- | --- |
| `InsightView.tsx` | An insight, drawn from its bound spec with the registry's components (§43). |
| `InsightWidgetBody.tsx` | A saved insight on a dashboard (§43): the page as composed, with its numbers re-read for this viewer each time the dashboard is drawn — never the owner's stored copy, which may hold rows this viewer may not see. |
| `registry.tsx` | The insight UI-spec registry: which component draws each node type (§43). |
| `spec.ts` | The insight registry on the client (§43): what each component is, checked at the boundary. |
| `specTypes.ts` | The insight node types (§43): what each registry component carries once its data is bound. |

## Folders

- [`src/components/insights/nodes`](nodes/docs.md) — Insight node components

## Tests

`InsightComponents.test.tsx`, `MapBlock.test.tsx`.

## Entry points and exports

- `InsightView.tsx` — `InsightView`, `Block`
- `InsightWidgetBody.tsx` — `InsightWidgetBody`
- `registry.tsx` — `NODE_BODIES`, `NodeBody`
- `spec.ts` — `* from ./specTypes`, `parseNode`, `parseBlocks`, `formatValue`
- `specTypes.ts` — `CHART_KINDS`, `RANKING_KINDS`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/components/knowledge`](../knowledge/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/components/dashboards/widgets`](../dashboards/widgets/docs.md), [`src/components/genui`](../genui/docs.md), [`src/pages/InsightsPage/parts`](../../pages/InsightsPage/parts/docs.md), [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md), [`src/pages/showcase/docs/templates`](../../pages/showcase/docs/templates/docs.md).

Part of [`src/components`](../docs.md).
