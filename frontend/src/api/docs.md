# `src/api` — The typed API layer

One module per backend area: the request and response types and a small object of calls (`xxxApi.list(...)`), all going through `client.ts`, which adds the session, the correlation id and the error shape. Pages and components never call `fetch` themselves; they call these from TanStack queries keyed by `lib/queryKeys`.

## Files

| File | What it is |
| --- | --- |
| `activity.ts` | The activity feed (§35) |
| `aiWidgets.ts` | The AI dashboard widgets' calls (§41): the briefing, and composing an AI chart |
| `analysis.ts` | Grouped analysis over any dataset (§2, §28, §44) |
| `announcements.ts` | Announcements — the platform talking to the people using it (§17, §34) |
| `apiClients.ts` | API clients and their credentials (§25) |
| `approvals.ts` | The approvals inbox (Time & decisions) |
| `assistant.ts` | The AI assistant (§41–46): conversations, a streamed turn, described filters, the daily brief and page help |
| `assistantLibrary.ts` | The assistant's library (§41): projects that group conversations under their own instructions, saved prompts, and the Data-mode tools a reader can switch off |
| `assistantHarness.ts` | The assistant as a small harness (§41): how full a conversation's context is, compacting it now, and the reader's assistant settings (kept in the `assistant` preference section, saved through `/api/me`) |
| `audit.ts` | How a field moved |
| `automations.ts` | Automations — condition → action, on the same tree the search builds (§49) |
| `bulk.ts` | One change over many records (§43, §75) |
| `calendar.ts` | The calendar (§19) |
| `catalog.ts` | The data catalogue (§65) |
| `chat.ts` | Team chat (§47) |
| `client.ts` | The HTTP client every request goes through |
| `comments.ts` | Comments on any record (§36) |
| `compare.ts` | Two or more records side by side (§47) |
| `dashboard.ts` | The list this tile drills into, filters already applied (§44) |
| `dashboards.ts` | Dashboards: a saved layout of widgets (§45, §67) |
| `developers.ts` | The developer portal (§31): the API reference read from the platform itself, captured examples, and API usage per client |
| `directory.ts` | The people directory — what every "pick a person" control reads |
| `explorer.ts` | Whether a create or edit form may write it (§9) |
| `exports.ts` | Exports somebody asked for and can come back to (§30) |
| `favorites.ts` | Bookmarks and recents (§38, §39) |
| `files.ts` | The file manager (§20) |
| `forms.ts` | Intake forms (Time & decisions): the designer's API and the public door |
| `groups.ts` | Groups (§11): sets of people, and the permissions being in one adds |
| `imports.ts` | Loading a spreadsheet somebody exported from something else (§29) |
| `insights.ts` | Insights (§43): a question about the records, answered as a page composed from a fixed registry of components |
| `integrations.ts` | Connected systems (§26) |
| `jobs.ts` | The background job queue (§23) |
| `kanban.ts` | Kanban boards (§18) |
| `knowledge.ts` | Ask your documents (§44): collections of files, where each file's reading stands, and questions answered with numbered citations |
| `logs.ts` | The system log (§22) |
| `mail.ts` | The mailbox (§14–§16) |
| `maps.ts` | Records on a map (§44, §61) |
| `me.ts` | How the assistant answers (§41) — the harness settings |
| `meta.ts` | The metadata endpoints, typed |
| `notifications.ts` | The categories the *type system* knows |
| `onboarding.ts` | Onboarding (§38): the checklist per role and sample data per area |
| `organizations.ts` | Organizations, departments and teams (§42) |
| `profile.ts` | A person's own page, and a colleague's (§40, §41) |
| `quality.ts` | Data quality — what is wrong with the records (§65) |
| `records.ts` | Whether a form may write it, and the limits the server will enforce (§9) |
| `relationships.ts` | How records connect (§44, §50): the overview, one record, the clustered network, a record's neighbours and the path between two |
| `reportDocuments.ts` | Report documents — a composed page, exported as PDF or DOCX (§28) |
| `reports.ts` | Saved reports (§28) |
| `roles.ts` | One role, as it is actually in force — not as it shipped |
| `search.ts` | Cross-entity search (§32) |
| `security.ts` | The reader's own security page (§41) |
| `settings.ts` | System settings and feature flags (§11, §27) |
| `sla.ts` | SLA policies and business-hours calendars (Time & decisions) |
| `tags.ts` | Tags — one shared vocabulary, applied to anything (§37) |
| `taskBoard.ts` | Where a task sits on the task board (§18) |
| `time.ts` | Time tracking (Time & decisions): the timer, entries, the week grid, timesheets, reports and the export |
| `users.ts` | A person as the directory lists them |
| `workflowGraph.ts` | Workflows as node graphs (§49) — what the canvas reads and writes |

## Folders

- [`src/api/docs`](docs/docs.md) — docs
- [`src/api/http`](http/docs.md) — HTTP client internals
- [`src/api/planning`](planning/docs.md) — Work planning (§18): the timeline, sprints and backlog, templates and recurring tasks
- [`src/api/recordsAnalytics`](recordsAnalytics/docs.md) — recordsAnalytics

## Tests

`assistant.test.ts`, `client.test.ts`, `clients.runtime.test.ts`, `contract.test.ts`, `decisions.helpers.test.ts`, `files.upload.test.ts`.

## Entry points and exports

- `activity.ts` — `activityApi`
- `aiWidgets.ts` — `aiWidgetsApi`
- `analysis.ts` — `analysisApi`, `panelFor`
- `announcements.ts` — `announcementsApi`
- `apiClients.ts` — `apiClientsApi`
- `approvals.ts` — `approvalsApi`, `age`
- `assistant.ts` — `assistantApi`, `parseEvents`, `streamTurn`
- `assistantLibrary.ts` — `libraryApi`, `LIBRARY_LIMITS`
- `assistantHarness.ts` — `contextUsed`, `ASSISTANT_DEFAULTS`, `STYLE_LABELS`, `harnessApi`
- `audit.ts` — `auditApi`
- `automations.ts` — `automationsApi`
- `bulk.ts` — `bulkApi`
- `calendar.ts` — `calendarApi`
- `catalog.ts` — `catalogApi`
- `chat.ts` — `CHAT_RESOURCE`, `chatApi`
- `client.ts` — `ApiError`, `setFeatureDisabledHandler`, `setTokenProvider`, `accessToken`, `setImpersonation`, `getImpersonation`, `lastFailedCorrelationId`, `setUnauthorizedHandler`…
- `comments.ts` — `commentsApi`
- `compare.ts` — `compareApi`
- `dashboard.ts` — `dashboardApi`, `CHART_KEYS`
- `dashboards.ts` — `dashboardsApi`
- `developers.ts` — `developersApi`
- `directory.ts` — `directoryApi`
- `explorer.ts` — `explorerApi`
- `exports.ts` — `exportsApi`
- `favorites.ts` — `favoritesApi`
- `files.ts` — `filesApi`, `putBytes`, `readableSize`
- `forms.ts` — `formsApi`, `isVisible`
- `groups.ts` — `groupsApi`
- `imports.ts` — `importsApi`
- `insights.ts` — `insightsApi`
- `integrations.ts` — `integrationsApi`
- `jobs.ts` — `jobsApi`
- `kanban.ts` — `kanbanApi`
- `knowledge.ts` — `knowledgeApi`, `isReading`, `failureText`
- `logs.ts` — `logsApi`
- `mail.ts` — `mailApi`
- `maps.ts` — `mapsApi`
- `me.ts` — `meApi`
- `meta.ts` — `metaApi`, `healthApi`
- `notifications.ts` — `NOTIFICATION_CATEGORIES`, `NOTIFICATION_SEVERITIES`, `notificationsApi`
- `onboarding.ts` — `onboardingApi`
- …and the remaining files' default exports, one per file.

## Neighbours

Uses: [`src`](../docs.md), [`src/components/explorer`](../components/explorer/docs.md).

Used by: [`src`](../docs.md), [`src/app`](../app/docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/auth`](../auth/docs.md), [`src/components`](../components/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/ProblemPage`](../components/ProblemPage/docs.md), [`src/components/analysis`](../components/analysis/docs.md), [`src/components/announcements`](../components/announcements/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/assistant/chat`](../components/assistant/chat/docs.md), [`src/components/audit`](../components/audit/docs.md), [`src/components/automations`](../components/automations/docs.md), [`src/components/automations/ActionListEditor`](../components/automations/ActionListEditor/docs.md), and 155 more.

Part of [`src`](../docs.md).
