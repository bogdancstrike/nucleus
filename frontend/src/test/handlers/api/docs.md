# `src/test/handlers/api` — Mock API handlers by area

The MSW route handlers for the core platform API, one module per area (integrations, API clients, organisations, groups, jobs and logs, mail and calendar, kanban, files, dashboards, reports, notifications, security, imports, exports, audit). `src/test/handlers.ts` spreads them, after the feature handler sets beside this folder, into the single `handlers` array the test server starts with.

## Files

| File | What it is |
| --- | --- |
| `announcementsAndTags.ts` | Mocked API: announcements, tags and comparison. |
| `apiClients.ts` | Mocked API: API clients and their credentials. |
| `automationsAndKanban.ts` | Mocked API: automations and kanban boards. |
| `dashboardsAndReports.ts` | Mocked API: dashboards, maps, the directory and saved reports. |
| `documentsAndBulk.ts` | Mocked API: report documents, analysis, explorer queries, bulk changes and insights. |
| `exportsAndAudit.ts` | Mocked API: exports and the audit log. |
| `favoritesAndSecurity.ts` | Mocked API: favourites, recents and the security page. |
| `groups.ts` | Mocked API: groups, members and grants. |
| `imports.ts` | Mocked API: the import wizard. |
| `integrations.ts` | Mocked API: the area handler sets, then integrations. |
| `mailAndCalendar.ts` | Mocked API: mail and the calendar. |
| `operations.ts` | Mocked API: jobs, logs, settings and feature flags. |
| `organizations.ts` | Mocked API: organisations, departments and teams. |
| `peopleAndNotifications.ts` | Mocked API: saved searches, notifications, users, roles, relationships and comments. |
| `profileAndFiles.ts` | Mocked API: profiles, activity, metadata, health, the dashboard summary and files. |
| `quality.ts` | Mocked API: data quality. |

## Entry points and exports

- `announcementsAndTags.ts` — `noticeTagHandlers`
- `apiClients.ts` — `apiClientHandlers`
- `automationsAndKanban.ts` — `automationKanbanHandlers`
- `dashboardsAndReports.ts` — `dashboardReportHandlers`
- `documentsAndBulk.ts` — `documentBulkHandlers`
- `exportsAndAudit.ts` — `exportAuditHandlers`
- `favoritesAndSecurity.ts` — `favoriteSecurityHandlers`
- `groups.ts` — `groupHandlers`
- `imports.ts` — `importHandlers`
- `integrations.ts` — `integrationHandlers`
- `mailAndCalendar.ts` — `mailCalendarHandlers`
- `operations.ts` — `operationsHandlers`
- `organizations.ts` — `organizationHandlers`
- `peopleAndNotifications.ts` — `peopleNotificationHandlers`
- `profileAndFiles.ts` — `profileFileHandlers`
- `quality.ts` — `qualityHandlers`

## Neighbours

Uses: [`src`](../../../docs.md), [`src/lib`](../../../lib/docs.md), [`src/test/fixtures`](../../fixtures/docs.md), [`src/test/handlers`](../docs.md).

Used by: [`src/test`](../../docs.md).

Part of [`src/test/handlers`](../docs.md).
