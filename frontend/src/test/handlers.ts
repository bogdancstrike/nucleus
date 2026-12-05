/**
 * The mocked API.
 *
 * Mocked at the network boundary rather than by stubbing modules, so a test
 * exercises the real client — the correlation header, the error envelope, the
 * query-string building — instead of a hand-written stand-in that agrees with
 * the code because the same person wrote both.
 *
 * The shapes here are copied from what the backend actually returns; the
 * contract test (planned) asserts they still match `/swagger.json`.
 */

import "./fixtures/session";
import "./fixtures/views";
import "./fixtures/explorerCatalogue";
import "./fixtures/explorerResults";
import "./fixtures/notificationsAndAudit";
import "./fixtures/peopleAndMaps";
import "./fixtures/dashboardsAndFiles";
import "./fixtures/records";
import "./fixtures/analysisAndReports";
import "./fixtures/documentsAndComments";
import "./fixtures/rolesUsersActivity";
import "./fixtures/announcementsAndKanban";
import "./fixtures/automationsAndCalendar";
import "./fixtures/mailSettingsFlags";
import "./fixtures/logsAndJobs";
import "./fixtures/groupsAndOrgs";
import "./fixtures/clientsAndIntegrations";
import "./fixtures/exports";
import "./fixtures/imports";
import "./fixtures/securityAndFavorites";
import { integrationHandlers } from "./handlers/api/integrations";
import { apiClientHandlers } from "./handlers/api/apiClients";
import { organizationHandlers } from "./handlers/api/organizations";
import { groupHandlers } from "./handlers/api/groups";
import { operationsHandlers } from "./handlers/api/operations";
import { mailCalendarHandlers } from "./handlers/api/mailAndCalendar";
import { automationKanbanHandlers } from "./handlers/api/automationsAndKanban";
import { noticeTagHandlers } from "./handlers/api/announcementsAndTags";
import { qualityHandlers } from "./handlers/api/quality";
import { profileFileHandlers } from "./handlers/api/profileAndFiles";
import { dashboardReportHandlers } from "./handlers/api/dashboardsAndReports";
import { documentBulkHandlers } from "./handlers/api/documentsAndBulk";
import { peopleNotificationHandlers } from "./handlers/api/peopleAndNotifications";
import { favoriteSecurityHandlers } from "./handlers/api/favoritesAndSecurity";
import { importHandlers } from "./handlers/api/imports";
import { exportAuditHandlers } from "./handlers/api/exportsAndAudit";

export const handlers = [
  ...integrationHandlers,
  ...apiClientHandlers,
  ...organizationHandlers,
  ...groupHandlers,
  ...operationsHandlers,
  ...mailCalendarHandlers,
  ...automationKanbanHandlers,
  ...noticeTagHandlers,
  ...qualityHandlers,
  ...profileFileHandlers,
  ...dashboardReportHandlers,
  ...documentBulkHandlers,
  ...peopleNotificationHandlers,
  ...favoriteSecurityHandlers,
  ...importHandlers,
  ...exportAuditHandlers,
];

export { appMeta, healthSnapshot, currentUser } from "./fixtures/session";
export { savedViews, dashboardSummary } from "./fixtures/views";
export { explorerCatalogue, entityRows } from "./fixtures/explorerCatalogue";
export { entityResult, entityInsights, explorerResult, globalResults, globalHits } from "./fixtures/explorerResults";
export { notificationRows, notificationCounts, notificationPage, auditCatalogue, auditRows, auditEntry, auditPage } from "./fixtures/notificationsAndAudit";
export { people, mapCatalogue, mapPlaces } from "./fixtures/peopleAndMaps";
export { savedDashboards, resetDashboards, storedFiles, fileFolders, resetFiles } from "./fixtures/dashboardsAndFiles";
export { recordDetail, projectRecord, ticketRecord, customerRecord, recordsByType } from "./fixtures/records";
export { analysisCatalogue, analysisResult, savedReports, resetReports } from "./fixtures/analysisAndReports";
export { documentPage, documentShape, recordTags, savedDocuments, renderedDocuments, recordComments, resetComments, connectionMap, recordNetwork } from "./fixtures/documentsAndComments";
export { roleMatrix, resetRoles, userRows, userDetail, userPage, tagVocabulary, activityEntries } from "./fixtures/rolesUsersActivity";
export { announcements, resetAnnouncements, kanbanBoards, kanbanLanes, kanbanCards, resetKanban } from "./fixtures/announcementsAndKanban";
export { automationRules, resetAutomations, calendarEvents, resetCalendar } from "./fixtures/automationsAndCalendar";
export { mailThreads, resetMail, settingRows, resetSettings, flagRows, resetFlags } from "./fixtures/mailSettingsFlags";
export { logRows, resetLogs, jobRows, resetJobs, jobsCanManage, setJobsCanManage } from "./fixtures/logsAndJobs";
export { groupRows, resetGroups, groupsCanMembers, groupsCanGrants, setGroupPrivileges, orgRows, resetOrgs, orgsCanManage, setOrgsCanManage } from "./fixtures/groupsAndOrgs";
export { apiClientRows, resetApiClients, integrationRows, resetIntegrations } from "./fixtures/clientsAndIntegrations";
export { exportRows, resetExports } from "./fixtures/exports";
export { importRows, resetImports } from "./fixtures/imports";
export { sessionRows, signInRows, securityEventRows, resetSecurity, bookmarkRows, recentRows, resetFavorites } from "./fixtures/securityAndFavorites";
