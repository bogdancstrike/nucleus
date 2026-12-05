# `src/app/routes` — routes

The route table, one module per area of the navigation (§1).

## Files

| File | What it is |
| --- | --- |
| `accountRoutes.tsx` | Data in and out, the template showcase, the reader's own account |
| `adminRoutes.tsx` | Administration, including the SLA and intake-form editors |
| `analyseRoutes.tsx` | Analyse: the builders, and the records-analytics pages (§12, §13, §22) |
| `findRoutes.tsx` | Find: the explorer, search, relationships, the catalogue and favourites |
| `index.ts` | The route table, one module per area of the navigation (§1) |
| `lazyPage.tsx` | What a route shows while its page's chunk downloads |
| `overviewRoutes.tsx` | Overview and AI: where a reader lands, and the assistant (§40, §41, §43, §44) |
| `recordRoutes.tsx` | Six datasets, six pages (§7) |
| `RouteHelpers.tsx` | A problem page as a route (§34) |
| `workRoutes.tsx` | Work: the tools people spend the day in, plus time and approvals |

## Entry points and exports

- `index.ts` — the folder's import: `accountRoutes`, `systemRoutes`, `adminRoutes`, `analyseRoutes`, `findRoutes`, `overviewRoutes`, `recordRoutes`, `workRoutes`
- `accountRoutes.tsx` — `accountRoutes`, `systemRoutes`
- `adminRoutes.tsx` — `adminRoutes`
- `analyseRoutes.tsx` — `analyseRoutes`
- `findRoutes.tsx` — `findRoutes`
- `lazyPage.tsx` — `RouteLoading`, `lazyPage`
- `overviewRoutes.tsx` — `overviewRoutes`
- `recordRoutes.tsx` — `recordRoutes`
- `RouteHelpers.tsx` — `ProblemRoute`, `NotFound`, `SavedSearchLink`, `LandingRedirect`
- `workRoutes.tsx` — `workRoutes`

## Neighbours

Uses: [`src/auth`](../../auth/docs.md), [`src/components/ProblemPage`](../../components/ProblemPage/docs.md), [`src/framework`](../../framework/docs.md), [`src/pages`](../../pages/docs.md), [`src/pages/ActivityPage`](../../pages/ActivityPage/docs.md), [`src/pages/AnalyticsPage`](../../pages/AnalyticsPage/docs.md), [`src/pages/AnnouncementsPage`](../../pages/AnnouncementsPage/docs.md), [`src/pages/AssistantPage`](../../pages/AssistantPage/docs.md), [`src/pages/AuditExplorerPage`](../../pages/AuditExplorerPage/docs.md), [`src/pages/CalendarPage`](../../pages/CalendarPage/docs.md), [`src/pages/ChartBuilderPage`](../../pages/ChartBuilderPage/docs.md), [`src/pages/ChatPage`](../../pages/ChatPage/docs.md), [`src/pages/ComparePage`](../../pages/ComparePage/docs.md), [`src/pages/DashboardPage`](../../pages/DashboardPage/docs.md), [`src/pages/DashboardsPage`](../../pages/DashboardsPage/docs.md), [`src/pages/DataCatalogPage`](../../pages/DataCatalogPage/docs.md), [`src/pages/DataExplorerPage`](../../pages/DataExplorerPage/docs.md), [`src/pages/DocsPage`](../../pages/DocsPage/docs.md), [`src/pages/DocumentsPage`](../../pages/DocumentsPage/docs.md), [`src/pages/EntityDetailPage`](../../pages/EntityDetailPage/docs.md), [`src/pages/ExportsPage`](../../pages/ExportsPage/docs.md), [`src/pages/FavoritesPage`](../../pages/FavoritesPage/docs.md), [`src/pages/FilesPage`](../../pages/FilesPage/docs.md), [`src/pages/GlobalSearchPage`](../../pages/GlobalSearchPage/docs.md), [`src/pages/HomePage`](../../pages/HomePage/docs.md), [`src/pages/ImportPage`](../../pages/ImportPage/docs.md), [`src/pages/InsightsPage`](../../pages/InsightsPage/docs.md), [`src/pages/KanbanPage`](../../pages/KanbanPage/docs.md), [`src/pages/MailPage`](../../pages/MailPage/docs.md), [`src/pages/MapsPage`](../../pages/MapsPage/docs.md), [`src/pages/NotificationsPage`](../../pages/NotificationsPage/docs.md), [`src/pages/OnboardingPage`](../../pages/OnboardingPage/docs.md), [`src/pages/PreferencesPage`](../../pages/PreferencesPage/docs.md), [`src/pages/ProfilePage`](../../pages/ProfilePage/docs.md), [`src/pages/RelationshipExplorerPage`](../../pages/RelationshipExplorerPage/docs.md), [`src/pages/ReportBuilderPage`](../../pages/ReportBuilderPage/docs.md), [`src/pages/ReportsPage`](../../pages/ReportsPage/docs.md), [`src/pages/RolesPage`](../../pages/RolesPage/docs.md), [`src/pages/SecurityPage`](../../pages/SecurityPage/docs.md), [`src/pages/SystemPage`](../../pages/SystemPage/docs.md), [`src/pages/UserDetailPage`](../../pages/UserDetailPage/docs.md), [`src/pages/UsersPage`](../../pages/UsersPage/docs.md), [`src/pages/WorkflowCanvasPage`](../../pages/WorkflowCanvasPage/docs.md), [`src/pages/WorkflowsPage`](../../pages/WorkflowsPage/docs.md), [`src/pages/admin`](../../pages/admin/docs.md), [`src/pages/admin/ApiClientsPage`](../../pages/admin/ApiClientsPage/docs.md), [`src/pages/admin/FlagsPage`](../../pages/admin/FlagsPage/docs.md), [`src/pages/admin/GroupsPage`](../../pages/admin/GroupsPage/docs.md), [`src/pages/admin/IntegrationsPage`](../../pages/admin/IntegrationsPage/docs.md), [`src/pages/admin/JobsPage`](../../pages/admin/JobsPage/docs.md), [`src/pages/admin/LogsPage`](../../pages/admin/LogsPage/docs.md), [`src/pages/admin/MaintenancePage`](../../pages/admin/MaintenancePage/docs.md), [`src/pages/admin/OrganizationsPage`](../../pages/admin/OrganizationsPage/docs.md), [`src/pages/admin/QualityPage`](../../pages/admin/QualityPage/docs.md), [`src/pages/admin/SettingsPage`](../../pages/admin/SettingsPage/docs.md), [`src/pages/admin/TagsPage`](../../pages/admin/TagsPage/docs.md), [`src/pages/decisions`](../../pages/decisions/docs.md), [`src/pages/decisions/ApprovalsPage`](../../pages/decisions/ApprovalsPage/docs.md), [`src/pages/decisions/SlaPoliciesPage`](../../pages/decisions/SlaPoliciesPage/docs.md), [`src/pages/decisions/TimePage`](../../pages/decisions/TimePage/docs.md), [`src/pages/entities/CustomersPage`](../../pages/entities/CustomersPage/docs.md), [`src/pages/entities/DevicesFleetPage`](../../pages/entities/DevicesFleetPage/docs.md), [`src/pages/entities/OrdersLedgerPage`](../../pages/entities/OrdersLedgerPage/docs.md), [`src/pages/entities/ProjectDeliveryPage`](../../pages/entities/ProjectDeliveryPage/docs.md), [`src/pages/entities/ProjectsPortfolioPage`](../../pages/entities/ProjectsPortfolioPage/docs.md), [`src/pages/entities/TaskDetailPage`](../../pages/entities/TaskDetailPage/docs.md), [`src/pages/entities/TasksBoardPage`](../../pages/entities/TasksBoardPage/docs.md), [`src/pages/entities/TicketConsolePage`](../../pages/entities/TicketConsolePage/docs.md), [`src/pages/entities/TicketsQueuePage`](../../pages/entities/TicketsQueuePage/docs.md), [`src/pages/recordsAnalytics`](../../pages/recordsAnalytics/docs.md), [`src/pages/recordsAnalytics/ContractDetailPage`](../../pages/recordsAnalytics/ContractDetailPage/docs.md), [`src/pages/recordsAnalytics/ContractsPage`](../../pages/recordsAnalytics/ContractsPage/docs.md), [`src/pages/recordsAnalytics/CustomerHealthPage`](../../pages/recordsAnalytics/CustomerHealthPage/docs.md), [`src/pages/showcase/ComponentsPage`](../../pages/showcase/ComponentsPage/docs.md), [`src/pages/showcase/TemplatesPage`](../../pages/showcase/TemplatesPage/docs.md), [`src/pages/work`](../../pages/work/docs.md), [`src/pages/work/SprintsPage`](../../pages/work/SprintsPage/docs.md).

Used by: [`src`](../../docs.md), [`src/framework/access`](../../framework/access/docs.md).

Part of [`src/app`](../docs.md).
