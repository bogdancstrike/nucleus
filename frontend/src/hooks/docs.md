# `src/hooks` — Shared hooks

Small hooks used across pages: URL-backed state and overlays, list search, debounced values, discard guards, Esc to close, sticky preferences, recent searches and auto-refresh.

## Files

| File | What it is |
| --- | --- |
| `useAutoRefresh.ts` | A refresh the reader turns on, per page (§53) |
| `useDebouncedValue.ts` | Delay rapidly changing values while preserving cancellation in query clients |
| `useDiscardGuard.ts` | Leaving with unsaved changes is a decision, not an accident (§74) |
| `useEscapeToClose.ts` | Esc closes an open popup wherever focus happens to be |
| `useFillHeight.ts` | Size an element to reach the bottom of the window, whatever sits above it |
| `useListSearch.ts` | A list page's address-backed filters with a debounced free-text box |
| `useRecentSearches.ts` | The last few things this person searched for, per dataset (§4) |
| `useSticky.ts` | `useState`, but the initial value is what this reader last chose (§72) |
| `useUrlOverlay.ts` | An overlay whose open state lives in the address (`?group=<id>`) |
| `useUrlState.ts` | A change to the address: a value sets the key, an empty one removes it |

## Tests

`useEscapeToClose.test.tsx`, `useFillHeight.test.tsx`, `useUrlOverlay.test.tsx`, `useUrlState.test.tsx`.

## Entry points and exports

- `useAutoRefresh.ts` — `REFRESH_CHOICES`, `refreshLabel`, `storedInterval`, `useAutoRefresh`
- `useDebouncedValue.ts` — `useDebouncedValue`
- `useDiscardGuard.ts` — `useDiscardGuard`
- `useEscapeToClose.ts` — `useEscapeToClose`
- `useFillHeight.ts` — `useFillHeight`
- `useListSearch.ts` — `useListSearch`
- `useRecentSearches.ts` — `useRecentSearches`
- `useSticky.ts` — `useSticky`
- `useUrlOverlay.ts` — `useUrlOverlay`
- `useUrlState.ts` — `applyParamChanges`, `useUrlState`

## Neighbours

Uses: [`src`](../docs.md), [`src/lib`](../lib/docs.md).

Used by: [`src/app/shell`](../app/shell/docs.md), [`src/components`](../components/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/analysis`](../components/analysis/docs.md), [`src/components/announcements`](../components/announcements/docs.md), [`src/components/automations/AutomationWizard`](../components/automations/AutomationWizard/docs.md), [`src/components/calendar/EventEditor`](../components/calendar/EventEditor/docs.md), [`src/components/collab/ChannelRail`](../components/collab/ChannelRail/docs.md), [`src/components/collab/Composer`](../components/collab/Composer/docs.md), [`src/components/dashboards`](../components/dashboards/docs.md), [`src/components/decisions`](../components/decisions/docs.md), [`src/components/docs`](../components/docs/docs.md), [`src/components/docs/DocView`](../components/docs/DocView/docs.md), [`src/components/explorer`](../components/explorer/docs.md), and 58 more.

Part of [`src`](../docs.md).
