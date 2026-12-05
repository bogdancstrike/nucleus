# `src/settings` — Reader settings and feature flags

The reader's preferences applied everywhere (`PreferencesProvider`) and feature flags read from the server (§27, §40).

## Files

| File | What it is |
| --- | --- |
| `externalMedia.ts` | Whether answers may load media from outside the installation (§ admin setting `ai.external_media`): OpenStreetMap tiles under a map, Wikipedia photos on a card |
| `features.ts` | Feature flags, read (§27) |
| `PreferencesProvider.tsx` | The reader's own settings, applied everywhere without being asked for (§40) |

## Tests

`externalMedia.test.tsx`, `features.test.tsx`.

## Entry points and exports

- `externalMedia.ts` — `EXTERNAL_MEDIA_SETTING`, `setExternalMedia`, `externalMediaAllowed`, `noteSettingSaved`, `useExternalMedia`
- `features.ts` — `FEATURES`, `ROUTE_FLAGS`, `flagForPath`, `navItemFlag`, `featureOn`, `useFeature`, `useFeatures`, `Feature`…
- `PreferencesProvider.tsx` — `PREFERENCE_DEFAULTS`, `PreferencesProvider`, `usePreferences`, `useDefaultPageSize`

## Neighbours

Uses: [`src/api`](../api/docs.md), [`src/auth`](../auth/docs.md), [`src/lib`](../lib/docs.md), [`src/live`](../live/docs.md).

Used by: [`src`](../docs.md), [`src/app`](../app/docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/commands`](../commands/docs.md), [`src/components`](../components/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/collab`](../components/collab/docs.md), [`src/components/dashboards`](../components/dashboards/docs.md), [`src/components/dashboards/kinds`](../components/dashboards/kinds/docs.md), [`src/components/decisions`](../components/decisions/docs.md), [`src/components/docs`](../components/docs/docs.md), [`src/components/docs/DocView`](../components/docs/DocView/docs.md), [`src/components/explorer`](../components/explorer/docs.md), and 28 more.

Part of [`src`](../docs.md).
