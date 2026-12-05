# `src/theme` — Design tokens and theme

The design tokens, the AntD theme built from them (`antd/`), the ECharts theme, `AppearanceProvider` (light/dark, density) and the declared UI conventions the convention tests enforce.

## Files

| File | What it is |
| --- | --- |
| `AppearanceProvider.tsx` | Appearance and density, applied to AntD and to the stylesheet at once |
| `conventions.ts` | The rules a control on a page follows, declared once (§60) |
| `echarts.ts` | The ECharts theme, from the same tokens as everything else |
| `metrics.ts` | Shape and size: radii, fonts, densities, layout widths and shadows |
| `palette.ts` | The colours: neutrals, ink, paper, the logo, the accent, the semantic tones and the chart series |
| `statusColors.ts` | The colour a status word gets, wherever it is shown: the vocabulary, the lookups, and a category's colour by position |
| `tokens.ts` | Exports `NEUTRAL`, `INK`, `PAPER`, `LOGO`, `ACCENT`, `SEMANTIC`…. |

## Folders

- [`src/theme/antd`](antd/docs.md) — antd

## Tests

`AppearanceProvider.test.tsx`, `contrast.test.ts`, `conventions.test.ts`, `motion.test.ts`, `palette.test.ts`.

## Entry points and exports

- `AppearanceProvider.tsx` — `THEME_COOKIE`, `shareAppearance`, `sharedAppearance`, `AppearanceProvider`, `useAppearance`
- `conventions.ts` — `FORBIDDEN_BUTTON_TYPES`, `DENSE_BY_CONSTRUCTION`, `EMPTY_STATE`, `ONE_OF_N`, `IN_PROSE_NAVIGATION`
- `echarts.ts` — `buildChartTheme`
- `metrics.ts` — `RADIUS`, `FONT`, `DENSITY`, `DENSITY_ZOOM`, `DENSITY_LABEL`, `LAYOUT`, `SHADOW`, `SHADOW_DARK`
- `palette.ts` — `NEUTRAL`, `INK`, `PAPER`, `LOGO`, `ACCENT`, `SEMANTIC`, `AVATAR_GROUND`, `SEMANTIC_INK`…
- `statusColors.ts` — `STATUS_COLORS`, `statusColor`, `knownStatusColor`, `categoryColor`
- `tokens.ts` — `NEUTRAL`, `INK`, `PAPER`, `LOGO`, `ACCENT`, `SEMANTIC`, `AVATAR_GROUND`, `SEMANTIC_INK`…

## Neighbours

Uses: [`src`](../docs.md).

Used by: [`src`](../docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/auth`](../auth/docs.md), [`src/components`](../components/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/charts`](../components/charts/docs.md), [`src/components/charts/kinds`](../components/charts/kinds/docs.md), [`src/components/dashboards/kinds`](../components/dashboards/kinds/docs.md), [`src/components/dashboards/widgets/modules`](../components/dashboards/widgets/modules/docs.md), [`src/components/developers`](../components/developers/docs.md), [`src/components/graph`](../components/graph/docs.md), [`src/components/health`](../components/health/docs.md), [`src/components/insights/nodes`](../components/insights/nodes/docs.md), [`src/components/maps`](../components/maps/docs.md), and 22 more.

Part of [`src`](../docs.md).
