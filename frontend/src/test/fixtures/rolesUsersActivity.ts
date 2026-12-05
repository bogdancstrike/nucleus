/** Roles, users, the tag vocabulary and the activity feed. */


export const SEEDED_ROLES = {
  items: [
    {
      id: "role-admin", code: "ADMINISTRATOR", name: "Administrator",
      description: "Unrestricted access.", rank: 100, color: "#dc2626",
      is_system: true, is_default: false,
      permissions: ["admin.access", "roles.manage", "records.view", "audit.view"],
      permission_labels: ["Administration area", "Manage roles", "View records", "View audit logs"],
      user_count: 3,
      default_permissions: ["admin.access", "roles.manage", "records.view", "audit.view"],
      customised: false, is_yours: true,
    },
    {
      id: "role-viewer", code: "VIEWER", name: "Viewer",
      description: "Read-only.", rank: 20, color: "#64748b",
      is_system: true, is_default: true,
      permissions: ["records.view"],
      permission_labels: ["View records"],
      user_count: 42,
      default_permissions: ["records.view", "reports.view"],
      customised: true, is_yours: false,
    },
  ],
  total: 2,
  permissions: {
    groups: [
      {
        name: "Records",
        permissions: [
          { code: "records.view", label: "View records" },
          { code: "audit.view", label: "View audit logs" },
        ],
      },
      {
        name: "Administration",
        permissions: [
          { code: "admin.access", label: "Administration area" },
          { code: "roles.manage", label: "Manage roles" },
        ],
      },
    ],
    total: 4,
  },
  your_role: "ADMINISTRATOR",
};

/**
 * The matrix the handlers serve, and a way back to how it started.
 *
 * A copy rather than the seed itself: the create handler pushes into `items`,
 * and without a reset the test that asserts "nothing was added here" ran after
 * the one that adds something and saw it. The same fixture hygiene the kanban
 * and mail fixtures needed.
 */
export const roleMatrix = { ...SEEDED_ROLES, items: [...SEEDED_ROLES.items] };

export function resetRoles(): void {
  roleMatrix.items = [...SEEDED_ROLES.items];
}

export const userRows = [
  {
    id: "user-1", email: "ada@nucleus.example", username: "admin",
    full_name: "Ada Administrator", initials: "AA", avatar_url: null,
    job_title: "Platform Administrator", status: "ACTIVE",
    role_code: "ADMINISTRATOR", role_name: "Administrator", role_color: "#dc2626",
    mfa_enabled: true, last_login_at: "2026-09-03T08:00:00Z", login_count: 412,
    group_names: [], created_at: "2025-01-01T00:00:00Z", updated_at: "2026-09-03T08:00:00Z",
  },
  {
    id: "user-2", email: "uma@nucleus.example", username: "user",
    full_name: "Uma User", initials: "UU", avatar_url: null,
    job_title: "Support Analyst", status: "ACTIVE",
    role_code: "VIEWER", role_name: "Viewer", role_color: "#64748b",
    mfa_enabled: false, last_login_at: "2026-09-01T10:00:00Z", login_count: 12,
    group_names: ["On-call"], created_at: "2025-06-01T00:00:00Z", updated_at: "2026-09-01T10:00:00Z",
  },
];

export const userDetail = {
  ...userRows[1]!,
  phone: "",
  locale: "en-GB",
  timezone: "Europe/Bucharest",
  profile_completeness: 80,
  organization: { id: "org-1", name: "Northwind Partners" },
  department: { id: "dep-1", name: "Support" },
  manager: { id: "user-1", name: "Ada Administrator" },
  groups: [{ id: "grp-1", name: "On-call", kind: "TEAM", permissions: ["jobs.manage"] }],
  access: {
    role_permissions: ["records.view", "reports.view"],
    group_permissions: { "On-call": ["jobs.manage"] },
    effective: ["jobs.manage", "records.view", "reports.view"],
    effective_labels: ["Manage jobs", "View records", "View reports"],
    from_groups_only: ["jobs.manage"],
  },
  sessions: [
    {
      id: "s1", device: "Chrome on Linux", ip_address: "10.2.0.4", location: "Bucharest",
      last_seen_at: "2026-09-03T09:30:00Z", revoked: false, trusted: true,
    },
  ],
  sign_ins: [
    {
      id: "l1", result: "SUCCESS", reason: "", ip_address: "10.2.0.4",
      location: "Bucharest", device: "Chrome on Linux", method: "PASSWORD",
      at: "2026-09-03T09:30:00Z",
    },
  ],
  can_manage: true,
  can_impersonate: true,
  impersonation_blocked_because: "",
};

export function userPage(items = userRows) {
  return {
    items,
    total: items.length,
    page: 1,
    page_size: 25,
    pages: 1,
    sort: "full_name",
    order: "asc",
    fields: [],
    facets: {
      role_code: [
        { value: "ADMINISTRATOR", count: 1 },
        { value: "VIEWER", count: 1 },
      ],
      status: [{ value: "ACTIVE", count: 2 }],
    },
    columns: ["full_name", "email", "role_code", "status", "last_login_at", "mfa_enabled"],
    statuses: ["ACTIVE", "INVITED", "SUSPENDED", "DISABLED"],
    can_manage: true,
    can_impersonate: true,
  };
}

/**
 * The activity feed (§35).
 *
 * Two things the handler has to model faithfully or the page's tests prove
 * nothing: the kind counts are over the *whole* match and do not move when a
 * kind is chosen, and every kind is present even at zero.
 */
/**
 * The tag vocabulary: one used, one on nothing, one system-owned.
 *
 * Three because the manager draws them differently — the used one's count is a
 * link, the unused one says "nothing", and the system one cannot be renamed or
 * removed.
 */
export const tagVocabulary = [
  {
    id: "tag-1", name: "urgent", slug: "urgent", color: "#dc2626",
    description: "Needs attention today.", category: "PRIORITY" as const,
    usage_count: 9, is_system: true,
  },
  {
    id: "tag-2", name: "documentation", slug: "documentation", color: "#059669",
    description: "Wants writing up.", category: "GENERAL" as const,
    usage_count: 8, is_system: false,
  },
  {
    id: "tag-3", name: "compliance", slug: "compliance", color: "#be123c",
    description: "", category: "GOVERNANCE" as const,
    usage_count: 0, is_system: false,
  },
];

export const activityEntries = [
  {
    id: "activity-1",
    occurred_at: "2026-09-07T10:30:00Z",
    kind: "STATUS",
    kind_label: "Status changes",
    action: "STATUS_CHANGE",
    actor: { id: "user-1", name: "Ada Administrator", initials: "AA" },
    resource_type: "project",
    resource_id: "project-1",
    resource_label: "Billing replatform",
    resource_path: "/projects/project-1",
    summary: "changed the status of project Billing replatform",
    changed: ["status"],
  },
  {
    id: "activity-2",
    occurred_at: "2026-09-07T08:05:00Z",
    kind: "COMMENT",
    kind_label: "Comments",
    action: "COMMENT",
    actor: { id: "user-2", name: "Mara Manager", initials: "MM" },
    resource_type: "ticket",
    resource_id: "ticket-1",
    resource_label: "Login fails after password reset",
    resource_path: "/tickets/ticket-1",
    summary: "commented on ticket Login fails after password reset",
    changed: [],
  },
  {
    id: "activity-3",
    occurred_at: "2026-09-05T16:40:00Z",
    kind: "SECURITY",
    kind_label: "Sign-ins",
    action: "IMPERSONATE",
    actor: { id: "user-1", name: "Ada Administrator", initials: "AA" },
    resource_type: null,
    resource_id: null,
    resource_label: null,
    // No path: an event about nothing in particular is not a link.
    resource_path: null,
    summary: "started acting as Uma User",
    changed: [],
  },
];

/** Counts over the whole match, whichever kind is chosen. */
export const ACTIVITY_KINDS = [
  { key: "RECORD", label: "Records", count: 12 },
  { key: "UPDATE", label: "Edits", count: 8 },
  { key: "STATUS", label: "Status changes", count: 3 },
  { key: "COMMENT", label: "Comments", count: 2 },
  { key: "FILE", label: "Files", count: 0 },
  { key: "ASSIGNMENT", label: "Assignments", count: 0 },
  { key: "SECURITY", label: "Sign-ins", count: 4 },
  { key: "SYSTEM", label: "System", count: 1 },
];
