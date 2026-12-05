# `src/components/layout` — Layout pieces

Small layout components: a glass panel's header row and the settings rail.

## Files

| File | What it is |
| --- | --- |
| `PanelHeader.tsx` | The heading row of a glass panel: a title on the left, and whatever acts on or counts the panel's content (a segmented filter, a "12 in total", an Attach button) on the right, wrapping under it when the panel is narrow. |
| `SettingsNav.tsx` | The design's settings rail: the page's sections, the current one lit. |

## Tests

`PanelHeader.test.tsx`.

## Entry points and exports

- `PanelHeader.tsx` — `PanelHeader`
- `SettingsNav.tsx` — `SettingsNav`

## Neighbours


Used by: [`src/components/recordsAnalytics`](../recordsAnalytics/docs.md), [`src/pages/PreferencesPage`](../../pages/PreferencesPage/docs.md), [`src/pages/SecurityPage`](../../pages/SecurityPage/docs.md), [`src/pages/recordsAnalytics`](../../pages/recordsAnalytics/docs.md), [`src/pages/recordsAnalytics/ContractDetailPage`](../../pages/recordsAnalytics/ContractDetailPage/docs.md), [`src/pages/recordsAnalytics/ContractsPage`](../../pages/recordsAnalytics/ContractsPage/docs.md), [`src/pages/recordsAnalytics/CustomerHealthPage`](../../pages/recordsAnalytics/CustomerHealthPage/docs.md).

Part of [`src/components`](../docs.md).
