# `src/pages` — Pages

One folder (or file) per route. A page folder holds `index.tsx`, a `use…Page` hook with what it reads and keeps in the address, and `parts/` for its sections; area folders (`admin/`, `decisions/`, `entities/`, `showcase/`…) group related pages.

## Files

| File | What it is |
| --- | --- |
| `AssistantPage.tsx` | `/assistant` — the chatbot, with the history of past conversations (§41). |
| `DevelopersPage.tsx` | `/developers` — the developer portal (§31). |

## Folders

- [`src/pages/ActivityPage`](ActivityPage/docs.md) — ActivityPage
- [`src/pages/AnalyticsPage`](AnalyticsPage/docs.md) — AnalyticsPage
- [`src/pages/AnnouncementsPage`](AnnouncementsPage/docs.md) — AnnouncementsPage
- [`src/pages/AuditExplorerPage`](AuditExplorerPage/docs.md) — AuditExplorerPage
- [`src/pages/CalendarPage`](CalendarPage/docs.md) — CalendarPage
- [`src/pages/ChartBuilderPage`](ChartBuilderPage/docs.md) — ChartBuilderPage
- [`src/pages/ChatPage`](ChatPage/docs.md) — ChatPage
- [`src/pages/ComparePage`](ComparePage/docs.md) — ComparePage
- [`src/pages/DashboardPage`](DashboardPage/docs.md) — /dashboard — the organisation dashboard
- [`src/pages/DashboardsPage`](DashboardsPage/docs.md) — DashboardsPage
- [`src/pages/DataCatalogPage`](DataCatalogPage/docs.md) — DataCatalogPage
- [`src/pages/DataExplorerPage`](DataExplorerPage/docs.md) — Data Explorer is the canonical composition of platform query primitives
- [`src/pages/DocsPage`](DocsPage/docs.md) — DocsPage
- [`src/pages/DocumentsPage`](DocumentsPage/docs.md) — /ai/documents — ask your documents
- [`src/pages/EntityDetailPage`](EntityDetailPage/docs.md) — EntityDetailPage
- [`src/pages/ExportsPage`](ExportsPage/docs.md) — ExportsPage
- [`src/pages/FavoritesPage`](FavoritesPage/docs.md) — FavoritesPage
- [`src/pages/FilesPage`](FilesPage/docs.md) — FilesPage
- [`src/pages/GlobalSearchPage`](GlobalSearchPage/docs.md) — GlobalSearchPage
- [`src/pages/HomePage`](HomePage/docs.md) — HomePage
- [`src/pages/ImportPage`](ImportPage/docs.md) — ImportPage
- [`src/pages/InsightsPage`](InsightsPage/docs.md) — /ai/insights — insights
- [`src/pages/KanbanPage`](KanbanPage/docs.md) — KanbanPage
- [`src/pages/MailPage`](MailPage/docs.md) — MailPage
- [`src/pages/MapsPage`](MapsPage/docs.md) — MapsPage
- [`src/pages/NotificationsPage`](NotificationsPage/docs.md) — /notifications — the notification centre
- [`src/pages/OnboardingPage`](OnboardingPage/docs.md) — OnboardingPage
- [`src/pages/PreferencesPage`](PreferencesPage/docs.md) — PreferencesPage
- [`src/pages/ProfilePage`](ProfilePage/docs.md) — ProfilePage
- [`src/pages/RelationshipExplorerPage`](RelationshipExplorerPage/docs.md) — RelationshipExplorerPage
- [`src/pages/ReportBuilderPage`](ReportBuilderPage/docs.md) — ReportBuilderPage
- [`src/pages/ReportsPage`](ReportsPage/docs.md) — ReportsPage
- [`src/pages/RolesPage`](RolesPage/docs.md) — RolesPage
- [`src/pages/SecurityPage`](SecurityPage/docs.md) — SecurityPage
- [`src/pages/SystemPage`](SystemPage/docs.md) — SystemPage
- [`src/pages/UserDetailPage`](UserDetailPage/docs.md) — UserDetailPage
- [`src/pages/UsersPage`](UsersPage/docs.md) — UsersPage
- [`src/pages/WorkflowCanvasPage`](WorkflowCanvasPage/docs.md) — WorkflowCanvasPage
- [`src/pages/WorkflowsPage`](WorkflowsPage/docs.md) — WorkflowsPage
- [`src/pages/admin`](admin/docs.md) — Administration pages
- [`src/pages/decisions`](decisions/docs.md) — Time and decisions pages
- [`src/pages/entities`](entities/docs.md) — Entity pages
- [`src/pages/recordsAnalytics`](recordsAnalytics/docs.md) — Records and analytics pages
- [`src/pages/showcase`](showcase/docs.md) — /showcase — components and templates
- [`src/pages/work`](work/docs.md) — Work pages

## Tests

`ActivityPage.test.tsx`, `AnalyticsPage.test.tsx`, `AnnouncementsPage.test.tsx`, `AssistantPage.test.tsx`, `AuditExplorerPage.test.tsx`, `CalendarPage.agenda.test.tsx`, `CalendarPage.more.test.tsx`, `CalendarPage.test.tsx`, `ChartBuilderPage.test.tsx`, `ChatPage.test.tsx`, `ComparePage.test.tsx`, `DashboardPage.test.tsx`, `DashboardsPage.more.test.tsx`, `DashboardsPage.test.tsx`, `DataExplorerPage.more.test.tsx`, `DataExplorerPage.test.tsx`, `DetailStates.test.tsx`, `DevelopersPage.test.tsx`, `DocsPage.test.tsx`, `DocumentsPage.collectionUploadsFiles.test.tsx`, `DocumentsPage.test.tsx`, `EntityPages.test.tsx`, `ExportsPage.askingOne.test.tsx`, `ExportsPage.file.test.tsx`, `ExportsPage.test.tsx`, `FavoritesPage.forgettingTrail.test.tsx`, `FavoritesPage.test.tsx`, `FilesPage.actingSeveralFiles.test.tsx`, `FilesPage.more.test.tsx`, `FilesPage.test.tsx`, `FindPages.cov.dataCatalogue.test.tsx`, `FindPages.cov.relationshipExplorer.test.tsx`, `FindPages.cov.test.tsx`, `HomePage.test.tsx`, `ImportPage.mappingColumns.test.tsx`, `ImportPage.running.test.tsx`, `ImportPage.test.tsx`, `InsightsPage.test.tsx`, `KanbanPage.kanbanBoard.test.tsx`, `KanbanPage.more.test.tsx`, `KanbanPage.test.tsx`, `MailPage.more.test.tsx`, `MailPage.readingConversation.test.tsx`, `MailPage.test.tsx`, `MapsPage.test.tsx`, `NotificationsPage.guessingReadState.test.tsx`, `NotificationsPage.test.tsx`, `OnboardingPage.test.tsx`, `PreferencesPage.test.tsx`, `ProfilePage.colleaguesPage.test.tsx`, `ProfilePage.test.tsx`, `ReportPages.reportBuilderDocument.test.tsx`, `ReportPages.test.tsx`, `ReportsPage.more.test.tsx`, `RolesPage.test.tsx`, `SecurityPage.signHistory.test.tsx`, `SecurityPage.test.tsx`, `SystemPage.test.tsx`, `UserDetailPage.more.test.tsx`, `UserPages.test.tsx`, `WorkflowCanvasPage.test.tsx`, `WorkflowsPage.test.tsx`.

## Entry points and exports

- `AssistantPage.tsx` — `default (AssistantPage)`
- `DevelopersPage.tsx` — `default (DevelopersPage)`, `renderTicks`

## Neighbours

Uses: [`src/api`](../api/docs.md), [`src/app`](../app/docs.md), [`src/auth`](../auth/docs.md), [`src/commands`](../commands/docs.md), [`src/components`](../components/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/developers`](../components/developers/docs.md), [`src/components/icons`](../components/icons/docs.md), [`src/hooks`](../hooks/docs.md), [`src/lib`](../lib/docs.md), [`src/styles`](../styles/docs.md).

Used by: [`src/app/routes`](../app/routes/docs.md).

Part of [`src`](../docs.md).
