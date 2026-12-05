# `src/test` — The test harness

What every unit test runs on: jsdom setup, the MSW server and the mocked API (`handlers.ts`, `handlers/`), the render helper with providers, viewport and pointer shims, and the source readers for convention tests; `devices/` sweeps every page at phone and tablet widths.

## Files

| File | What it is |
| --- | --- |
| `collabLive.ts` | A stand-in for the live channel in component tests (§47): pages subscribe through `useLiveEvents`, and a test plays the server with `emitLive` |
| `decisions.ts` | The fixture administrator with the Time & decisions permissions added |
| `environment.ts` | Jsdom, with Node's own abort primitives left in place |
| `handlers.ts` | The mocked API |
| `pointerShim.ts` | Jsdom has no PointerEvent, and without one `fireEvent.pointer*` builds a bare Event that loses clientX/clientY — so a drag test would drag nowhere |
| `render.tsx` | The render helper every component test uses |
| `server.ts` | Exports `server`. |
| `setup.ts` | Vitest setup: jest-dom matchers, the MSW server started and reset around every test. |
| `sources.ts` | The shipped source files, for the tests that assert a rule about *all* of them |
| `viewport.ts` | A pretend window width, for the tests that are about a layout |

## Folders

- [`src/test/devices`](devices/docs.md) — devices
- [`src/test/fixtures`](fixtures/docs.md) — Mock API fixtures
- [`src/test/handlers`](handlers/docs.md) — Mocked API by area
- [`src/test/stubs`](stubs/docs.md) — Test stubs

## Tests

`a11y.test.ts`, `docs.test.ts`, `fileSize.test.ts`, `isolation.test.ts`, `stylesheets.test.ts`.

## Entry points and exports

- `collabLive.ts` — `useMockLiveEvents`, `emitLive`
- `decisions.ts` — `grantDecisions`, `onlyPermissions`
- `environment.ts` — `default`
- `handlers.ts` — `handlers`, `appMeta`, `healthSnapshot`, `currentUser`, `savedViews`, `dashboardSummary`, `explorerCatalogue`, `entityRows`…
- `pointerShim.ts` — `pointAt`
- `render.tsx` — `makeQueryClient`, `renderWithProviders`
- `server.ts` — `server`
- `sources.ts` — `SRC`, `shippedFiles`, `shippedSources`, `pageSources`, `jsxElements`, `routerSource`, `stylesheetSource`
- `viewport.ts` — `WIDTHS`, `viewport`, `restoreViewport`

## Neighbours

Uses: [`src/auth`](../auth/docs.md), [`src/commands`](../commands/docs.md), [`src/live`](../live/docs.md), [`src/settings`](../settings/docs.md), [`src/theme`](../theme/docs.md).

Part of [`src`](../docs.md).
