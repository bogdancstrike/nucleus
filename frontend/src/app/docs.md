# `src/app` — The application shell and its wiring

What every page sits in: the shell (`AppShell`, sidebar, header, phone and tablet navigation), the route table and navigation entries, the error boundary, Back that means back, and the per-page guided tours (`tours.ts`, `PageTour`).

## Files

| File | What it is |
| --- | --- |
| `AppShell.tsx` | The application shell (§1), in the glass design |
| `bootProbe.ts` | What the boot page waits for, when the boot failed |
| `ErrorBoundary.tsx` | What stands between one component throwing and a white page (§34) |
| `history.tsx` | "Back" that does what back means |
| `PageTour.tsx` | The Help button, doing something (§77) |
| `records.ts` | The datasets whose *records* have a page of their own (§8) |
| `tours.ts` | The guided tour of whichever page a reader is on (§77) |

## Folders

- [`src/app/navigation`](navigation/docs.md) — navigation
- [`src/app/routes`](routes/docs.md) — routes
- [`src/app/shell`](shell/docs.md) — The shell's parts
- [`src/app/tour`](tour/docs.md) — Page-tour helpers
- [`src/app/tourStops`](tourStops/docs.md) — Tour stops by area

## Tests

`App.cov.test.tsx`, `AppShell.layouts.test.tsx`, `AppShell.test.tsx`, `bootProbe.test.ts`, `ErrorBoundary.test.tsx`, `featureGates.test.tsx`, `featureOffSurfaces.test.tsx`, `history.test.tsx`, `navigation.test.tsx`, `PageTour.test.tsx`, `records.test.ts`, `routes.test.ts`, `tours.test.ts`.

## Entry points and exports

- `AppShell.tsx` — `AppShell`
- `bootProbe.ts` — `SignInUnavailable`, `discoveryUrl`, `signInProbe`
- `ErrorBoundary.tsx` — `ErrorBoundary`
- `history.tsx` — `useSmartBack`, `URL_OVERLAY`, `OverlayHistory`, `useScrollMemory`
- `PageTour.tsx` — `TAKE_TOUR_EVENT`, `requestTour`, `placementFor`, `PageTour`
- `records.ts` — `RECORD_PAGES`
- `tours.ts` — `TOURS`, `tourFor`

## Neighbours

Uses: [`src/api`](../api/docs.md), [`src/auth`](../auth/docs.md), [`src/components`](../components/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/ProblemPage`](../components/ProblemPage/docs.md), [`src/components/announcements`](../components/announcements/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/lib`](../lib/docs.md), [`src/pages/PreferencesPage`](../pages/PreferencesPage/docs.md), [`src/settings`](../settings/docs.md).

Used by: [`src`](../docs.md), [`src/components`](../components/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/automations/AutomationDrawer`](../components/automations/AutomationDrawer/docs.md), [`src/components/dashboards`](../components/dashboards/docs.md), [`src/components/docs`](../components/docs/docs.md), [`src/components/explorer`](../components/explorer/docs.md), [`src/components/explorer/AdvancedSearchDrawer`](../components/explorer/AdvancedSearchDrawer/docs.md), [`src/components/explorer/SavedSearchDrawer`](../components/explorer/SavedSearchDrawer/docs.md), [`src/components/files`](../components/files/docs.md), [`src/components/health`](../components/health/docs.md), [`src/components/kanban/CardDrawer`](../components/kanban/CardDrawer/docs.md), [`src/components/profile`](../components/profile/docs.md), and 31 more.

Part of [`src`](../docs.md).
