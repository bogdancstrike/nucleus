# `src/lib` — Shared logic

Plain functions and constants with no UI of their own: query keys, formats, errors, refresh rules after a write, calendar arithmetic, downloads, confirmations, stale-build recovery; `gridSheet/` holds the spreadsheet grid's logic.

## Files

| File | What it is |
| --- | --- |
| `appPath.ts` | Whether a link target is a path inside this application. |
| `calendarGrid.ts` | The arithmetic behind a calendar grid (§19). |
| `chime.ts` | The sound a notification makes, when the reader has asked for one (§17, §40). |
| `confirm.tsx` | Asking before doing something that cannot be taken back (§73). |
| `dashboardLayout.ts` | How the organisation dashboard lays its panels out — kept apart from the page so the arithmetic can be tested without rendering ECharts. |
| `download.ts` | Hand a signed download URL to the browser. |
| `errors.ts` | One failure, one sentence — in one place. |
| `formats.ts` | The reader's own date, time and number formats (§40). |
| `queryKeys.ts` | Every React Query key in the application, by root. |
| `refresh.ts` | What has to be re-read after a record is written (§9, §73). |
| `serverFieldError.ts` | Put a server's validation message on the field it names. |
| `staleBuild.ts` | Recovering from a redeploy under an open tab. |
| `sticky.ts` | State that survives a refresh, without pretending to be saved (§72). |
| `text.ts` | Render an unknown value as text a person can read. |
| `time.ts` | Timestamps, rendered the two ways an operational screen needs them. |

## Folders

- [`src/lib/gridSheet`](gridSheet/docs.md) — gridSheet

## Tests

`appPath.test.ts`, `calendarGrid.test.ts`, `chime.test.ts`, `confirm.test.tsx`, `dashboardLayout.test.ts`, `download.test.ts`, `errors.test.ts`, `formats.test.ts`, `gridSheet.test.ts`, `serverFieldError.test.ts`, `staleBuild.test.tsx`, `time.test.ts`.

## Entry points and exports

- `appPath.ts` — `isAppPath`
- `calendarGrid.ts` — `VIEWS`, `startOfDay`, `startOfWeek`, `addMonths`, `addDays`, `monthGrid`, `weekGrid`, `rangeFor`…
- `chime.ts` — `chime`
- `confirm.tsx` — `COPY_MEANS`, `confirmDelete`, `confirmRemove`, `confirmCopy`
- `dashboardLayout.ts` — `HIDDEN_ON_DASHBOARD`, `balancedColumns`, `packSpans`
- `download.ts` — `startDownload`
- `errors.ts` — `errorText`, `apiMessage`, `errorToast`, `apiMessageToast`
- `formats.ts` — `DEFAULT_FORMATS`, `applyFormats`, `currentFormats`, `formatDate`, `formatDateTime`, `formatTime`, `formatNumber`, `formatSample`
- `queryKeys.ts` — `queryKeys`, `STALE`
- `refresh.ts` — `refreshRecordViews`
- `serverFieldError.ts` — `placeServerFieldError`
- `staleBuild.ts` — `isStaleChunkError`, `reloadForNewBuild`, `resetStaleBuildState`, `installStaleBuildRecovery`
- `sticky.ts` — `readSticky`, `writeSticky`
- `text.ts` — `asText`
- `time.ts` — `parseInstant`, `relativeTime`, `absoluteTime`, `dayBucket`, `groupByDay`

## Neighbours

Uses: [`src/api`](../api/docs.md).

Used by: [`src`](../docs.md), [`src/api`](../api/docs.md), [`src/app`](../app/docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/auth`](../auth/docs.md), [`src/components`](../components/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/announcements`](../components/announcements/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/assistant/chat`](../components/assistant/chat/docs.md), [`src/components/audit`](../components/audit/docs.md), [`src/components/automations`](../components/automations/docs.md), [`src/components/automations/AutomationDrawer`](../components/automations/AutomationDrawer/docs.md), [`src/components/automations/AutomationWizard`](../components/automations/AutomationWizard/docs.md), and 148 more.

Part of [`src`](../docs.md).
