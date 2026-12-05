/** Notifications and the audit log. */


/** Six notifications for the signed-in user, three of them unread. */
export const notificationRows = [
  {
    id: "n1", category: "ASSIGNMENT", severity: "INFO",
    title: "Mara Manager assigned you TSK-00042", body: "Migrate the billing exports",
    icon: "user-check", is_read: false, read_at: null, link: "/tasks/task-1",
    resource_type: "task", resource_id: "task-1",
    actor_id: "u2", actor_label: "Mara Manager",
    group_key: "assignment:task", created_at: "2026-09-03T11:40:00Z",
  },
  {
    id: "n2", category: "SECURITY", severity: "CRITICAL",
    title: "New sign-in from an unrecognised device", body: "Bucharest, Chrome on Linux",
    icon: "shield", is_read: false, read_at: null, link: "/settings/security",
    resource_type: "user", resource_id: "u1",
    actor_id: null, actor_label: null,
    group_key: "security:user", created_at: "2026-09-03T09:15:00Z",
  },
  {
    id: "n3", category: "APPROVAL", severity: "WARNING",
    title: "Approval requested for ORD-00311", body: "18 400 EUR — awaiting your sign-off",
    icon: "check-circle", is_read: true, read_at: "2026-09-03T10:00:00Z",
    link: "/orders/order-1", resource_type: "order", resource_id: "order-1",
    actor_id: "u3", actor_label: "Otto Operator",
    group_key: "approval:order", created_at: "2026-09-02T16:05:00Z",
  },
];

export const notificationCounts = {
  unread: 2,
  by_category: { ASSIGNMENT: 1, SECURITY: 1 },
  by_severity: { INFO: 1, CRITICAL: 1 },
  recent: 2,
};

export function notificationPage(items = notificationRows, extra: Record<string, unknown> = {}) {
  return {
    items,
    total: items.length,
    page: 1,
    page_size: 25,
    pages: 1,
    sort: "created_at",
    order: "desc",
    grouped: false,
    // The filter's choices, as the server publishes them — including `ALERT`,
    // which automations write and which the hard-coded browser list had never
    // heard of.
    categories: ["MENTION", "ASSIGNMENT", "APPROVAL", "ALERT", "SYSTEM", "SECURITY", "REPORT"],
    severities: ["INFO", "WARNING", "CRITICAL"],
    ...notificationCounts,
    ...extra,
  };
}

export const auditCatalogue = {
  fields: [
    { name: "occurred_at", label: "When", kind: "datetime", sortable: true, filterable: true, searchable: false, facet: false, operators: ["before", "after", "between"], choices: [] },
    { name: "action", label: "Action", kind: "enum", sortable: true, filterable: true, searchable: false, facet: true, operators: ["eq", "ne", "in", "not_in"], choices: [] },
    { name: "actor_label", label: "Actor", kind: "text", sortable: true, filterable: true, searchable: true, facet: true, operators: ["eq", "contains"], choices: [] },
  ],
  default_columns: ["occurred_at", "actor_label", "action", "resource_type", "resource_label", "result"],
  default_sort: "occurred_at",
  actions: ["CREATE", "UPDATE", "DELETE", "EXPORT", "IMPERSONATE"],
  results: ["SUCCESS", "FAILURE", "DENIED", "PARTIAL"],
  total: 1000,
};

export const auditRows = [
  {
    id: "audit-1", occurred_at: "2026-09-03T11:00:00Z", action: "UPDATE", result: "SUCCESS",
    resource_type: "ticket", resource_id: "ticket-1", resource_label: "TIC-00042",
    actor_id: "u2", actor_label: "Mara Manager", actor_role: "MANAGER",
    impersonated: false, impersonator_label: "", correlation_id: "abc123",
    message: "", changed_field_count: 2,
  },
  {
    id: "audit-2", occurred_at: "2026-09-03T10:30:00Z", action: "DELETE", result: "DENIED",
    resource_type: "project", resource_id: "project-9", resource_label: "Atlas rollout",
    actor_id: "u5", actor_label: "Uma User", actor_role: "VIEWER",
    impersonated: true, impersonator_label: "Ada Administrator", correlation_id: "def456",
    message: "delete refused", changed_field_count: 0,
  },
];

export const auditEntry = {
  ...auditRows[0]!,
  ip_address: "10.4.2.19",
  user_agent: "Mozilla/5.0",
  organization_id: "org-1",
  metadata: { source: "ui" },
  state_before: { status: "OPEN", assignee: "Ana Pop", note: null },
  state_after: { status: "CLOSED", assignee: null, note: "resolved on call" },
  changed_fields: ["assignee", "note", "status"],
  changes: [
    { field: "assignee", from: "Ana Pop", to: null, kind: "cleared" },
    { field: "note", from: null, to: "resolved on call", kind: "added" },
    { field: "status", from: "OPEN", to: "CLOSED", kind: "changed" },
  ],
};

export function auditPage(items = auditRows) {
  return {
    items,
    total: items.length,
    page: 1,
    page_size: 25,
    pages: 1,
    sort: "occurred_at",
    order: "desc",
    fields: auditCatalogue.fields,
    facets: {
      action: [{ value: "UPDATE", count: 1 }, { value: "DELETE", count: 1 }],
      resource_type: [{ value: "ticket", count: 1 }, { value: "project", count: 1 }],
    },
    columns: auditCatalogue.default_columns,
  };
}
