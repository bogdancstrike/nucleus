# `src/theme/antd` — antd

The AntD theme, derived from `tokens.ts`.

## Files

| File | What it is |
| --- | --- |
| `appearance.ts` | The design's dark accent — lavender on plum — and the ink written on it. |
| `componentTokens.ts` | Layout, navigation, tables and buttons — the components with structural tokens. |
| `cssVariables.ts` | The tokens the stylesheet needs as CSS custom properties. |
| `globalTokens.ts` | The global tokens: colours, type, radii, heights and shadows for one mode and density. |
| `index.ts` | The AntD theme, derived from `tokens.ts`. |
| `modeVariables.ts` | The custom properties that differ between the two modes, as two tables rather than a condition per line — a value is looked up, not decided. |

## Entry points and exports

- `index.ts` — the folder's import: `DARK_ACCENT`, `resolveAppearance`, `cssVariables`, `buildTheme`
- `appearance.ts` — `DARK_ACCENT`, `DARK_ON_ACCENT`, `resolveAppearance`
- `componentTokens.ts` — `componentTokens`
- `cssVariables.ts` — `cssVariables`
- `globalTokens.ts` — `globalTokens`
- `modeVariables.ts` — `MODE_VARIABLES`

## Neighbours

Uses: [`src/theme`](../docs.md).

Used by: [`src/pages/showcase/docs`](../../pages/showcase/docs/docs.md), [`src/theme`](../docs.md).

Part of [`src/theme`](../docs.md).
