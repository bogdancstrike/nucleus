# `src/test/fixtures` — Mock API fixtures

The data behind the mocked API: what each endpoint answers, the in-memory stores a test can write to, and the `reset*` functions that put them back between tests. Split by area out of `src/test/handlers.ts`, which re-exports every name, so tests keep importing from `@/test/handlers`.

## Files

| File | What it is |
| --- | --- |
| `analysisAndReports.ts` | The analysis catalogue and results, and saved reports. |
| `announcementsAndKanban.ts` | Announcements and kanban boards, lanes and cards. |
| `automationsAndCalendar.ts` | Automation rules and runs, and calendar events. |
| `clientsAndIntegrations.ts` | API clients and their credentials, and integrations. |
| `dashboardsAndFiles.ts` | Saved dashboards and stored files, with their seeds and resets. |
| `documentsAndComments.ts` | Report document shapes, tags, saved documents, record comments, the connection map and the record network. |
| `explorerCatalogue.ts` | The Data Explorer's catalogue, per-dataset rows and facets. |
| `explorerResults.ts` | Query results, dataset insights and global search answers. |
| `exports.ts` | Exports somebody asked for. |
| `groupsAndOrgs.ts` | Groups and organisations, departments and teams. |
| `imports.ts` | Import runs: files, mappings and preview rows. |
| `logsAndJobs.ts` | System log lines and background jobs. |
| `mailSettingsFlags.ts` | Mail threads, system settings and feature flags. |
| `notificationsAndAudit.ts` | Notifications and the audit log. |
| `peopleAndMaps.ts` | The people directory and the maps catalogue and places. |
| `records.ts` | One record fixture per type, by the type a route asks for. |
| `rolesUsersActivity.ts` | Roles, users, the tag vocabulary and the activity feed. |
| `securityAndFavorites.ts` | The security page's sessions and events, and favourites and recents. |
| `session.ts` | The session the mocked API answers for: app metadata, health, the signed-in user, and the echo helper that returns the correlation id. |
| `views.ts` | Saved views and the organisation dashboard's summary. |

## Entry points and exports

- `analysisAndReports.ts` — `analysisCatalogue`, `analysisResult`, `savedReports`, `REPORT_SEED`, `resetReports`
- `announcementsAndKanban.ts` — `announcements`, `seedAnnouncements`, `resetAnnouncements`, `announcementCategories`, `kanbanBoards`, `kanbanLanes`, `kanbanCards`, `card`…
- `automationsAndCalendar.ts` — `automationRules`, `automation`, `seedAutomations`, `resetAutomations`, `automationRun`, `calendarEvents`, `occurrence`, `seedCalendar`…
- `clientsAndIntegrations.ts` — `apiClientRows`, `mintCounter`, `mintedSecret`, `credential`, `apiClient`, `API_CREDENTIALS`, `seedApiClients`, `resetApiClients`…
- `dashboardsAndFiles.ts` — `savedDashboards`, `DASHBOARD_KINDS`, `seedDashboards`, `resetDashboards`, `dashboardById`, `storedFiles`, `fileFolders`, `seedFiles`…
- `documentsAndComments.ts` — `documentPage`, `documentShape`, `recordTags`, `savedDocuments`, `DOCUMENT_SEED`, `renderedDocuments`, `recordComments`, `COMMENT_SEED`…
- `explorerCatalogue.ts` — `explorerCatalogue`, `field`, `entityRows`, `entityFacets`
- `explorerResults.ts` — `entityResult`, `entityInsights`, `explorerResult`, `globalResults`, `globalHits`
- `exports.ts` — `exportRows`, `exportOf`, `seedExports`, `resetExports`, `exportDatasets`, `exportSizes`, `exportCatalogue`
- `groupsAndOrgs.ts` — `groupRows`, `GROUP_KINDS`, `group`, `seedGroups`, `resetGroups`, `groupsCanMembers`, `groupsCanGrants`, `setGroupPrivileges`…
- `imports.ts` — `importRows`, `importColumns`, `importStaged`, `importOf`, `seedImports`, `resetImports`, `importDetail`, `importCatalogue`
- `logsAndJobs.ts` — `logRows`, `LOG_LEVELS`, `logLine`, `seedLogs`, `resetLogs`, `atLeast`, `matchingLogs`, `byNewest`…
- `mailSettingsFlags.ts` — `mailThreads`, `mailMessage`, `mailThread`, `seedMail`, `resetMail`, `settingRows`, `setting`, `seedSettings`…
- `notificationsAndAudit.ts` — `notificationRows`, `notificationCounts`, `notificationPage`, `auditCatalogue`, `auditRows`, `auditEntry`, `auditPage`
- `peopleAndMaps.ts` — `people`, `mapCatalogue`, `mapPlaces`
- `records.ts` — `recordDetail`, `projectRecord`, `ticketRecord`, `customerRecord`, `recordsByType`
- `rolesUsersActivity.ts` — `SEEDED_ROLES`, `roleMatrix`, `resetRoles`, `userRows`, `userDetail`, `userPage`, `tagVocabulary`, `activityEntries`…
- `securityAndFavorites.ts` — `sessionRows`, `signInRows`, `securityEventRows`, `CURRENT_SESSION`, `sessionOf`, `seedSecurity`, `resetSecurity`, `sessionList`…
- `session.ts` — `appMeta`, `healthSnapshot`, `currentUser`, `text`, `echo`
- `views.ts` — `savedViews`, `dashboardSummary`

## Neighbours

Uses: [`src`](../../docs.md), [`src/api`](../../api/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/test`](../docs.md), [`src/test/handlers/api`](../handlers/api/docs.md).

Part of [`src/test`](../docs.md).
