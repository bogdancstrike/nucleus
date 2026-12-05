/**
 * The starter page templates (§61) — each a file in `./templates`, rendered
 * live as its own thumbnail and shown as its own code, so the picture, the
 * skeleton and the copy are one thing.
 *
 * Every starter is also classified under one page layout, in
 * `src/pages/showcase/templates/*Layouts.ts` (`starters`), and
 * `templates.test.ts` fails when one is missing from there.
 */

export type StarterGroup = "ai" | "data" | "analytics" | "work" | "account" | "states";

/** The groups, in the order the gallery offers them. */
export const STARTER_GROUPS: { key: StarterGroup; label: string }[] = [
  { key: "ai", label: "AI" },
  { key: "data", label: "Data" },
  { key: "analytics", label: "Analytics" },
  { key: "work", label: "Work" },
  { key: "account", label: "Account & admin" },
  { key: "states", label: "States" },
];

export interface StarterTemplate {
  id: string;
  name: string;
  group: StarterGroup;
  /** When this is the right page to start from. */
  when: string;
  /** What it is built from. */
  pieces: string[];
  /** A real page built this way, to open. */
  example?: string;
}

export const STARTERS: StarterTemplate[] = [
  // AI
  { id: "ai-chat", group: "ai", name: "AI chat with rich answers", when: "A conversation whose answers are live components: KPIs and charts, places on a map, a calculator you can drag.", pieces: ["MessageBubble", "RichAnswer", "openui-lang", "useUrlParam"], example: "/assistant" },
  { id: "insights", group: "ai", name: "Insight report", when: "A generated finding: the numbers, the chart, where it happens on a map and what to do next.", pieces: ["InsightView", "kpi · chart · map nodes", "Segmented"], example: "/ai/insights" },
  // Data
  { id: "advanced-search", group: "data", name: "Advanced search with rules", when: "Finding records by conditions — nested AND / OR groups — with the matches live underneath.", pieces: ["ConditionBuilder", "conditionTree", "Table"], example: "/explore" },
  { id: "search-results", group: "data", name: "Search results", when: "One box across every record type, results grouped, ranked and highlighted.", pieces: ["Search bar", "HighlightedText", "Segmented"], example: "/find/global" },
  { id: "list-page", group: "data", name: "List page", when: "A collection people search, filter and page through — the most common page in the product.", pieces: ["PageHeader", "ListBar", "Table", "StatusTag", "Bulk bar"], example: "/admin/users" },
  { id: "wizard", group: "data", name: "Import wizard", when: "Bringing a CSV in: the file, the column mapping, the rows that will fail, then the result.", pieces: ["Steps", "Upload.Dragger", "Column mapping", "Validation table"], example: "/import" },
  { id: "export-center", group: "data", name: "Exports", when: "Taking data out: choose the rows, columns and format, then follow the job to its download.", pieces: ["Form", "Checkbox.Group", "Progress", "Table"], example: "/exports" },
  { id: "compare", group: "data", name: "Compare", when: "Two or three records side by side, differences marked.", pieces: ["Table with a row per field", "Switch"], example: "/compare" },
  { id: "audit-log", group: "data", name: "Audit log", when: "Who changed what, when — filtered by actor and action, each row opening to its diff.", pieces: ["AuditDiff", "Table expandable", "RangePicker"], example: "/admin/audit" },
  // Analytics
  { id: "dashboard", group: "analytics", name: "Dashboard", when: "Numbers someone checks every morning, compared with the period before.", pieces: ["StatCard", "ChartCard", "Segmented"], example: "/dashboard" },
  { id: "analytics", group: "analytics", name: "Analytics", when: "Exploring a metric: a trend, the funnel behind it, where it comes from and a cohort grid.", pieces: ["ChartCard", "StatCard", "Segmented", "Table"], example: "/analytics" },
  { id: "dashboards-gallery", group: "analytics", name: "Dashboards gallery", when: "Every dashboard a reader can open: theirs, shared ones, and the one that is home.", pieces: ["Card grid", "Segmented", "Dropdown"], example: "/dashboards" },
  { id: "my-dashboard", group: "analytics", name: "My dashboard", when: "A personal page of widgets someone adds, arranges, resizes and removes.", pieces: ["WidgetGrid", "Add widget modal", "Customize mode"], example: "/home" },
  { id: "status-page", group: "analytics", name: "Status page", when: "Is everything up: each service's state, ninety days of uptime and the incidents behind the gaps.", pieces: ["Uptime bars", "Timeline", "StatusTag"], example: "/admin/health" },
  // Work
  { id: "kanban", group: "work", name: "Kanban board", when: "Work moving through lanes with limits — dragged, or moved from the keyboard.", pieces: ["LaneColumn", "KanbanCardTile", "useBoardDrag"], example: "/kanban" },
  { id: "board", group: "work", name: "Pipeline board", when: "Deals moving through stages, each column totalling what it is worth.", pieces: ["Lane cards", "Move menu", "Money"], example: "/contracts" },
  { id: "approval-inbox", group: "work", name: "Approval inbox", when: "Requests waiting on you: the queue, the one open, and approve or reject with a reason.", pieces: ["Split queue", "Descriptions", "useUrlParam"], example: "/approvals" },
  { id: "split-view", group: "work", name: "Split list / detail", when: "Working through a queue: the next item is always one click away.", pieces: ["Queue card", "Detail card"], example: "/tickets" },
  { id: "detail-page", group: "work", name: "Detail page", when: "One record: its facts beside its conversation or history, with the verbs in the header.", pieces: ["PageHeader + onBack", "Tabs", "Descriptions"], example: "/tickets" },
  { id: "record-timeline", group: "work", name: "Record with timeline", when: "A record read as its story: every change, comment and call in order, with the facts beside it.", pieces: ["Timeline", "Descriptions", "Comment box"], example: "/customers" },
  { id: "calendar", group: "work", name: "Calendar", when: "Scheduling: a month at a glance, the day's agenda, and a new event in two fields.", pieces: ["Calendar", "Agenda list", "Modal form"], example: "/calendar" },
  { id: "messaging", group: "work", name: "Team chat", when: "Channels and direct messages: the rail, the thread and a composer that sends.", pieces: ["Channel rail", "Message list", "PersonAvatar"], example: "/chat" },
  { id: "file-manager", group: "work", name: "File manager", when: "Folders and files: browse, switch grid or list, upload and preview.", pieces: ["Tree", "Breadcrumb", "Upload", "Segmented"], example: "/files" },
  { id: "feed", group: "work", name: "Activity feed", when: "What happened, grouped by day so the boundary is easy to find.", pieces: ["Day cards", "Feed rows", "PersonAvatar"], example: "/activity" },
  { id: "multi-step-form", group: "work", name: "Multi-step form", when: "A long form split into steps, each validated before the next, with a review at the end.", pieces: ["Steps", "Form validation", "Descriptions"], example: "/admin/forms" },
  { id: "form-page", group: "work", name: "Form page", when: "A create too big for a modal, with a way back.", pieces: ["PageHeader + onBack", "Form in two columns"], example: "/reports/builder" },
  // Account & admin
  { id: "settings", group: "account", name: "Settings", when: "Configuration in titled sections, each saying what it affects.", pieces: ["Section nav", "Form", "Switch"], example: "/admin/settings" },
  { id: "notifications", group: "account", name: "Notification centre", when: "Everything addressed to you, by kind, with read state and one-click actions.", pieces: ["Tabs", "List", "Badge"], example: "/notifications" },
  { id: "pricing-usage", group: "account", name: "Plan and usage", when: "What the account pays for, how much of it is used, and the invoices.", pieces: ["Plan cards", "Progress", "Table"] },
  { id: "roles-matrix", group: "account", name: "Roles and permissions", when: "Who may do what: a matrix of roles against permissions, toggled in place.", pieces: ["Matrix table", "Checkbox", "Search"], example: "/admin/roles" },
  { id: "team-directory", group: "account", name: "Team directory", when: "The people: find someone by team or skill and see how to reach them.", pieces: ["PersonAvatar", "Card grid", "Segmented"], example: "/admin/users" },
  { id: "integrations", group: "account", name: "Integrations", when: "A catalogue of connections: what each does, which are on, and connecting one.", pieces: ["Card grid", "Switch", "Drawer"], example: "/admin/integrations" },
  { id: "onboarding", group: "account", name: "Onboarding", when: "The first visit: a checklist with progress, and the one action that starts each step.", pieces: ["Progress", "Checklist", "EmptyState"], example: "/onboarding" },
  { id: "help-center", group: "account", name: "Help centre", when: "Answers people look for themselves: search, topics and the common questions.", pieces: ["Search", "Collapse", "Card grid"], example: "/docs" },
  { id: "area-index", group: "account", name: "Area index", when: "A map of an area: where things are and what each is for.", pieces: ["Area map cards", "NxIcon tiles"], example: "/admin" },
  // States
  { id: "empty-page", group: "states", name: "Empty state", when: "The first visit: nothing yet, and the action that makes the first one.", pieces: ["EmptyState", "Primary button"], example: "/dashboards" },
  { id: "error-page", group: "states", name: "Error state", when: "The data could not be loaded: what failed, the id to quote, a retry.", pieces: ["FailureAlert"], example: "/errors/500" },
];

/** One starter by id, or `undefined`. */
export function starterOf(id: string | null | undefined): StarterTemplate | undefined {
  return STARTERS.find((starter) => starter.id === id);
}
