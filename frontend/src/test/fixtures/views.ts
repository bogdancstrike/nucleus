/** Saved views and the organisation dashboard's summary. */

import { currentUser } from "./session";

/**
 * Saved views of the task list, in the four shapes the menu must tell apart
 * (§46): one plain, one the reader's own default, one built in the rule builder
 * and so not applicable to a list, and one somebody else owns.
 */
export const savedViews = [
  {
    id: "5a5e0001-0000-0000-0000-000000000001",
    name: "In progress, mine first",
    description: "What the stand-up walks through.",
    resource_type: "task",
    scope: "PRIVATE",
    owner: { id: currentUser.user.id, name: currentUser.user.full_name, email: currentUser.user.email },
    can_edit: true,
    members: [],
    condition_tree: null,
    condition_text: null,
    filters: { status: "IN_PROGRESS" },
    query_text: "",
    sort: "due_date",
    order: "asc",
    columns: ["reference", "title", "status", "due_date"],
    page_size: 25,
    view_mode: "table",
    is_favorite: false,
    is_default: false,
    rule_count: 0,
    use_count: 12,
    last_used_at: "2026-09-01T09:00:00Z",
    created_at: "2026-06-01T09:00:00Z",
    updated_at: "2026-09-01T09:00:00Z",
  },
  {
    id: "5a5e0001-0000-0000-0000-000000000002",
    name: "Critical only",
    description: null,
    resource_type: "task",
    scope: "PRIVATE",
    owner: { id: currentUser.user.id, name: currentUser.user.full_name, email: currentUser.user.email },
    can_edit: true,
    members: [],
    condition_tree: null,
    condition_text: null,
    filters: { priority: "CRITICAL" },
    query_text: "audit",
    sort: "priority",
    order: "desc",
    columns: ["reference", "title", "priority"],
    page_size: 50,
    view_mode: "table",
    is_favorite: true,
    is_default: true,
    rule_count: 0,
    use_count: 40,
    last_used_at: "2026-09-02T09:00:00Z",
    created_at: "2026-05-01T09:00:00Z",
    updated_at: "2026-09-02T09:00:00Z",
  },
  {
    id: "5a5e0001-0000-0000-0000-000000000003",
    name: "Overdue or unassigned",
    description: "Built in the rule builder.",
    resource_type: "task",
    scope: "PUBLIC",
    owner: { id: currentUser.user.id, name: currentUser.user.full_name, email: currentUser.user.email },
    can_edit: true,
    members: [],
    condition_tree: { type: "group", conjunction: "OR", children1: {} },
    condition_text: "Due date before today OR Assignee is empty",
    filters: {},
    query_text: "",
    sort: "due_date",
    order: "asc",
    columns: ["reference", "title", "due_date"],
    page_size: 25,
    view_mode: "table",
    is_favorite: false,
    is_default: false,
    rule_count: 2,
    use_count: 3,
    last_used_at: null,
    created_at: "2026-04-01T09:00:00Z",
    updated_at: "2026-04-01T09:00:00Z",
  },
  {
    id: "5a5e0001-0000-0000-0000-000000000004",
    name: "Delivery team backlog",
    description: null,
    resource_type: "task",
    scope: "PUBLIC",
    owner: {
      id: "00000000-0000-0000-0000-000000000002",
      name: "Marcus Manager",
      email: "manager@nucleus.example",
    },
    can_edit: false,
    members: [],
    condition_tree: null,
    condition_text: null,
    filters: { status: "TODO" },
    query_text: "",
    sort: "created_at",
    order: "desc",
    columns: ["reference", "title", "status"],
    page_size: 25,
    view_mode: "table",
    is_favorite: false,
    // Somebody else's default, which must decide nothing for this reader.
    is_default: true,
    rule_count: 0,
    use_count: 90,
    last_used_at: "2026-08-01T09:00:00Z",
    created_at: "2026-03-01T09:00:00Z",
    updated_at: "2026-08-01T09:00:00Z",
  },
];

export const dashboardSummary = {
  period: {
    key: "last_30_days",
    from: "2026-08-04T00:00:00Z",
    to: "2026-09-03T00:00:00Z",
    previous_from: "2026-07-05T00:00:00Z",
    previous_to: "2026-08-04T00:00:00Z",
    options: [
      { key: "last_7_days", label: "Last 7 days" },
      { key: "last_30_days", label: "Last 30 days" },
      { key: "custom", label: "Custom range" },
    ],
  },
  kpis: [
    {
      key: "revenue", label: "Revenue", value: 38137905.7, unit: "EUR",
      previous: 14990574.89, change_percent: 154.4, trend: "up", polarity: "up_is_good",
      icon: "euro", accent: "success", link: "/orders?status=PAID",
      hint: "Excludes cancelled and refunded orders",
    },
    {
      key: "sla_breached", label: "SLA breaches", value: 326, unit: "",
      previous: 143, change_percent: 128, trend: "up", polarity: "down_is_good",
      icon: "alert-triangle", accent: "danger", link: "/tickets?sla_breached=true", hint: "",
    },
  ],
  charts: {
    grain: "day",
    revenue_over_time: {
      kind: "area", title: "Revenue over time",
      series: [
        { bucket: "2026-08-04T00:00:00Z", value: 1200 },
        { bucket: "2026-08-05T00:00:00Z", value: 2400 },
      ],
    },
    tasks_by_status: {
      kind: "bar", title: "Tasks by status",
      series: [{ name: "DONE", value: 141 }, { name: "BLOCKED", value: 33 }],
    },
    // A stacked shape as well as a flat one: the grouped kinds read `group`
    // and `groups`, and a fixture with only ungrouped panels cannot tell a
    // renderer that ignores them from one that does not.
    revenue_by_channel: {
      kind: "stacked-area", title: "What the revenue is made of",
      description: "Booked orders in the selected period, by channel",
      unit: "currency",
      groups: ["WEB", "PARTNER"],
      series: [
        { bucket: "2026-08-04T00:00:00Z", group: "WEB", value: 900 },
        { bucket: "2026-08-04T00:00:00Z", group: "PARTNER", value: 300 },
        { bucket: "2026-08-05T00:00:00Z", group: "WEB", value: 1500 },
        { bucket: "2026-08-05T00:00:00Z", group: "PARTNER", value: 900 },
      ],
    },
  },
  alerts: [
    {
      key: "sla_breaches", severity: "CRITICAL", count: 310,
      message: "310 open tickets have breached their SLA",
      link: "/tickets?sla_breached=true", icon: "alert-triangle",
    },
  ],
  activity: [
    {
      id: "a1", kind: "RECORD", action: "CREATE", actor: "Ada Administrator",
      summary: "created ticket File upload fails above 10 MB",
      resource_type: "ticket", resource_id: "t1", resource_label: "TIC-00001",
      occurred_at: "2026-09-03T09:00:00Z",
    },
  ],
  generated_at: "2026-09-03T12:00:00Z",
};
