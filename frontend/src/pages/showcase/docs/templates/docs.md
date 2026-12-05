# `src/pages/showcase/docs/templates` — Starter page templates

One starter page per file, built from the shared components with sample data; `templateRegistry.ts` lists them, the gallery draws each live as its thumbnail and shows the file as the code to copy. Every one is classified under a layout and mounted by `starters.test.tsx`.

## Files

| File | What it is |
| --- | --- |
| `advanced-search.tsx` | Advanced search with rules — Finding records by conditions — nested AND / OR groups — with the matches live underneath. |
| `ai-chat.tsx` | AI chat with rich answers — A conversation whose answers are live components: KPIs and charts, places on a map, a calculator you can drag. |
| `analytics.tsx` | Analytics — Exploring a metric: a trend, the funnel behind it, where it comes from and a cohort grid. |
| `approval-inbox.tsx` | Approval inbox — Requests waiting on you: the queue, the one open, and approve or reject with a reason. |
| `area-index.tsx` | Area index — A map of an area: where things are and what each is for. |
| `audit-log.tsx` | Audit log — Who changed what, when — filtered by actor and action, each row opening to its diff. |
| `board.tsx` | Pipeline board — Deals moving through stages, each column totalling what it is worth. |
| `calendar.tsx` | Calendar — Scheduling: a month at a glance, the day's agenda, and a new event in two fields. |
| `compare.tsx` | Compare — Two or three records side by side, differences marked. |
| `dashboard.tsx` | Dashboard — Numbers someone checks every morning, compared with the period before. |
| `dashboards-gallery.tsx` | Dashboards gallery — Every dashboard a reader can open: theirs, shared ones, and the one that is home. |
| `detail-page.tsx` | Detail page — One record: its facts beside its conversation or history, with the verbs in the header. |
| `empty-page.tsx` | Empty state — The first visit: nothing yet, and the action that makes the first one. |
| `error-page.tsx` | Error state — The data could not be loaded: what failed, the id to quote, a retry. |
| `export-center.tsx` | Exports — Taking data out: choose the rows, columns and format, then follow the job to its download. |
| `feed.tsx` | Activity feed — What happened, grouped by day so the boundary is easy to find. |
| `file-manager.tsx` | File manager — Folders and files: browse, switch grid or list, upload and preview. |
| `form-page.tsx` | Form page — A create too big for a modal, with a way back. |
| `help-center.tsx` | Help centre — Answers people look for themselves: search, topics and the common questions. |
| `insights.tsx` | Insight report — A generated finding: the numbers, the chart, where it happens on a map and what to do next. |
| `integrations.tsx` | Integrations — A catalogue of connections: what each does, which are on, and connecting one. |
| `kanban.tsx` | Kanban board — Work moving through lanes with limits — dragged, or moved from the keyboard. |
| `list-page.tsx` | List page — A collection people search, filter and page through — the most common page in the product. |
| `messaging.tsx` | Team chat — Channels and direct messages: the rail, the thread and a composer that sends. |
| `multi-step-form.tsx` | Multi-step form — A long form split into steps, each validated before the next, with a review at the end. |
| `my-dashboard.tsx` | My dashboard — A personal page of widgets someone adds, arranges, resizes and removes. |
| `notifications.tsx` | Notification centre — Everything addressed to you, by kind, with read state and one-click actions. |
| `onboarding.tsx` | Onboarding — The first visit: a checklist with progress, and the one action that starts each step. |
| `pricing-usage.tsx` | Plan and usage — What the account pays for, how much of it is used, and the invoices. |
| `record-timeline.tsx` | Record with timeline — A record read as its story: every change, comment and call in order, with the facts beside it. |
| `roles-matrix.tsx` | Roles and permissions — Who may do what: a matrix of roles against permissions, toggled in place. |
| `search-results.tsx` | Search results — One box across every record type, results grouped, ranked and highlighted. |
| `settings.tsx` | Settings — Configuration in titled sections, each saying what it affects. |
| `split-view.tsx` | Split list / detail — Working through a queue: the next item is always one click away. |
| `status-page.tsx` | Status page — Is everything up: each service's state, ninety days of uptime and the incidents behind the gaps. |
| `team-directory.tsx` | Team directory — The people: find someone by team or skill and see how to reach them. |
| `wizard.tsx` | Import wizard — Bringing a CSV in: the file, the column mapping, the rows that will fail, then the result. |

## Entry points and exports

- `advanced-search.tsx` — `default (AdvancedSearchTemplate)`
- `ai-chat.tsx` — `default (AiChatTemplate)`
- `analytics.tsx` — `default (AnalyticsTemplate)`
- `approval-inbox.tsx` — `default (ApprovalInboxTemplate)`
- `area-index.tsx` — `default (AreaIndexTemplate)`
- `audit-log.tsx` — `default (AuditLogTemplate)`
- `board.tsx` — `default (BoardTemplate)`
- `calendar.tsx` — `default (CalendarTemplate)`
- `compare.tsx` — `default (CompareTemplate)`
- `dashboard.tsx` — `default (DashboardTemplate)`
- `dashboards-gallery.tsx` — `default (DashboardsGalleryTemplate)`
- `detail-page.tsx` — `default (DetailPageTemplate)`
- `empty-page.tsx` — `default (EmptyPageTemplate)`
- `error-page.tsx` — `default (ErrorPageTemplate)`
- `export-center.tsx` — `default (ExportCenterTemplate)`
- `feed.tsx` — `default (FeedTemplate)`
- `file-manager.tsx` — `default (FileManagerTemplate)`
- `form-page.tsx` — `default (FormPageTemplate)`
- `help-center.tsx` — `default (HelpCenterTemplate)`
- `insights.tsx` — `default (InsightsTemplate)`
- `integrations.tsx` — `default (IntegrationsTemplate)`
- `kanban.tsx` — `default (KanbanTemplate)`
- `list-page.tsx` — `default (ListPageTemplate)`
- `messaging.tsx` — `default (MessagingTemplate)`
- `multi-step-form.tsx` — `default (MultiStepFormTemplate)`
- `my-dashboard.tsx` — `default (MyDashboardTemplate)`
- `notifications.tsx` — `default (NotificationsTemplate)`
- `onboarding.tsx` — `default (OnboardingTemplate)`
- `pricing-usage.tsx` — `default (PricingUsageTemplate)`
- `record-timeline.tsx` — `default (RecordTimelineTemplate)`
- `roles-matrix.tsx` — `default (RolesMatrixTemplate)`
- `search-results.tsx` — `default (SearchResultsTemplate)`
- `settings.tsx` — `default (SettingsTemplate)`
- `split-view.tsx` — `default (SplitViewTemplate)`
- `status-page.tsx` — `default (StatusPageTemplate)`
- `team-directory.tsx` — `default (TeamDirectoryTemplate)`
- `wizard.tsx` — `default (WizardTemplate)`

## Neighbours

Uses: [`src/api`](../../../../api/docs.md), [`src/components`](../../../../components/docs.md), [`src/components/assistant/chat`](../../../../components/assistant/chat/docs.md), [`src/components/audit`](../../../../components/audit/docs.md), [`src/components/calendar/MonthGrid`](../../../../components/calendar/MonthGrid/docs.md), [`src/components/collab/ChannelRail`](../../../../components/collab/ChannelRail/docs.md), [`src/components/collab/MessageItem`](../../../../components/collab/MessageItem/docs.md), [`src/components/dashboards`](../../../../components/dashboards/docs.md), [`src/components/explorer`](../../../../components/explorer/docs.md), [`src/components/explorer/ConditionBuilder`](../../../../components/explorer/ConditionBuilder/docs.md), [`src/components/insights`](../../../../components/insights/docs.md), [`src/components/kanban/LaneColumn`](../../../../components/kanban/LaneColumn/docs.md), [`src/components/kanban/useBoardDrag`](../../../../components/kanban/useBoardDrag/docs.md), [`src/framework`](../../../../framework/docs.md), [`src/lib`](../../../../lib/docs.md), [`src/styles`](../../../../styles/docs.md), [`src/theme`](../../../../theme/docs.md).

Part of [`src/pages/showcase/docs`](../docs.md).
