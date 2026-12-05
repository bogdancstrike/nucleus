/** Mail threads, system settings and feature flags. */



/**
 * A mailbox (§14–§16).
 *
 * Chosen so the page's own distinctions are exercisable: an unread thread, a
 * read one, a starred one, a multi-message conversation, one with a draft in
 * it, and one in another folder — plus a template with a placeholder, because
 * "this still says {{ name }}" is the warning the composer exists to give.
 */
export const mailThreads: Record<string, unknown>[] = [];

export function mailMessage(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    reference: "<MAIL-000001@nucleus.local>",
    subject: "A conversation",
    from: { name: "Mara Manager", email: "manager@nucleus.example", initials: "MM" },
    to: [{ name: "Ada Administrator", email: "admin@nucleus.example" }],
    cc: [],
    bcc: [],
    body: "First paragraph.\n\nSecond paragraph.",
    preview: "First paragraph.",
    folder: "INBOX",
    is_read: true,
    is_starred: false,
    is_draft: false,
    priority: "NORMAL",
    sent_at: "2026-09-06T09:00:00Z",
    read_at: "2026-09-06T09:05:00Z",
    attachment_count: 0,
    attachments: [],
    ...overrides,
  };
}

export function mailThread(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    folder: "INBOX",
    message_count: 1,
    unread_count: 0,
    has_attachments: false,
    is_starred: false,
    is_important: false,
    labels: [],
    last_message_at: "2026-09-06T09:00:00Z",
    participants: [
      { name: "Mara Manager", email: "manager@nucleus.example", initials: "MM" },
      { name: "Ada Administrator", email: "admin@nucleus.example", initials: "AA" },
    ],
    snippet: "First paragraph.",
    created_at: "2026-09-06T09:00:00Z",
    has_draft: false,
    messages: [],
    ...overrides,
  };
}

export function seedMail(): void {
  mailThreads.length = 0;
  mailThreads.push(
    mailThread({
      id: "thread-1",
      subject: "Weekly operations summary",
      // Unread: the state the list renders as weight *and* a dot, and the one
      // the folder rail badges.
      unread_count: 1,
      labels: ["Escalation"],
      messages: [
        mailMessage({ id: "msg-1", thread_id: "thread-1", is_read: false, read_at: null }),
      ],
    }),
    mailThread({
      id: "thread-2",
      subject: "Change freeze over the release weekend",
      is_starred: true,
      message_count: 3,
      messages: [
        mailMessage({ id: "msg-2a", thread_id: "thread-2", body: "Oldest." }),
        mailMessage({ id: "msg-2b", thread_id: "thread-2", body: "Middle." }),
        mailMessage({
          id: "msg-2c", thread_id: "thread-2", body: "Newest.",
          sent_at: "2026-09-07T09:00:00Z",
        }),
      ],
    }),
    mailThread({
      id: "thread-3",
      subject: "Proposal for the field service rollout",
      folder: "DRAFTS",
      has_draft: true,
      messages: [
        mailMessage({
          id: "msg-3", thread_id: "thread-3", folder: "DRAFTS", is_draft: true,
          sent_at: null, read_at: null, body: "Half written.",
          from: { name: "Ada Administrator", email: "admin@nucleus.example", initials: "AA" },
          to: [],
        }),
      ],
    }),
  );
}

seedMail();

export function resetMail(): void {
  seedMail();
}

/**
 * System settings and feature flags (§11, §27).
 *
 * One of each declared type, because the page renders its controls from the
 * declaration and a fixture of all-strings would assert nothing: a boolean, a
 * choice, a bounded number, a plain string, and one secret.
 */
export const settingRows: Record<string, unknown>[] = [];

export function setting(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    category: "general",
    description: "What it does.",
    value_type: "string",
    options: {},
    is_secret: false,
    requires_restart: false,
    changed: false,
    updated_at: "2026-09-01T09:00:00Z",
    ...overrides,
  };
}

export function seedSettings(): void {
  settingRows.length = 0;
  settingRows.push(
    setting({ key: "app.name", label: "Application name", value: "Nucleus", default: "Nucleus" }),
    setting({
      key: "ui.density", label: "Default table density", category: "appearance",
      value_type: "choice", value: "middle", default: "middle",
      options: { choices: ["compact", "middle", "comfortable"] },
    }),
    setting({
      key: "security.mfa_required", label: "Require MFA", category: "security",
      value_type: "boolean", value: false, default: false,
    }),
    setting({
      key: "retention.log_days", label: "Log retention", category: "retention",
      value_type: "duration", value: 60, default: 30, changed: true,
      requires_restart: true,
      options: { minimum: 1, maximum: 365, unit: "days" },
    }),
    setting({
      key: "integrations.webhook_signing_key", label: "Webhook signing key",
      category: "security", value: "••••••••", default: "••••••••", is_secret: true,
    }),
  );
}

seedSettings();

export function resetSettings(): void {
  seedSettings();
}

/** The grouped shape the page renders, built from whatever the rows now say. */
export function settingsPage() {
  const groups: Record<string, Record<string, unknown>[]> = {};
  for (const row of settingRows) {
    const key = String(row["category"]);
    (groups[key] ??= []).push(row);
  }
  return {
    groups: Object.entries(groups)
      .sort(([left], [right]) => left.localeCompare(right))
      .map(([key, items]) => ({
        key,
        label: key.charAt(0).toUpperCase() + key.slice(1),
        items,
      })),
    total: settingRows.length,
    categories: Object.entries(groups).map(([key, items]) => ({
      key,
      label: key.charAt(0).toUpperCase() + key.slice(1),
      count: items.length,
    })),
    value_types: ["string", "integer", "boolean", "choice", "json", "duration"],
    changed: settingRows.filter((row) => row["changed"]).length,
    restart_pending: settingRows.filter((row) => row["changed"] && row["requires_restart"])
      .length,
  };
}

export const flagRows: Record<string, unknown>[] = [];

export function flag(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    description: "What it guards.",
    environment: "production",
    stage: "BETA",
    rollout_percentage: 0,
    target_roles: [],
    target_user_ids: [],
    experimental: false,
    last_toggled_at: null,
    updated_at: "2026-09-01T09:00:00Z",
    on_for_me: false,
    partial: false,
    ...overrides,
  };
}

export function seedFlags(): void {
  flagRows.length = 0;
  flagRows.push(
    flag({
      key: "dark-mode", name: "Dark mode", enabled: true, rollout_percentage: 100,
      stage: "GA", on_for_me: true, last_toggled_at: "2026-08-20T09:00:00Z",
    }),
    // Enabled and partial: the row the page exists to explain — on, and not
    // on for this reader.
    flag({
      key: "csv-import", name: "CSV import wizard", enabled: true,
      rollout_percentage: 10, partial: true, on_for_me: false, area: "data",
    }),
    // A catalogue flag that gates things, so turning it off is confirmed
    // with what disappears (§27).
    flag({
      key: "time-tracking", name: "Time tracking", enabled: true, rollout_percentage: 100,
      on_for_me: true, area: "work", in_catalogue: true, default_on: true,
      controls: {
        routes: ["/time"], nav: ["/time"], components: ["Timer pill in the header"],
        endpoints: [{ methods: ["GET", "POST"], url: "/api/time/timer" }],
        jobs: [], live: [], payload_rules: [], dependents: [],
      },
    }),
    flag({ key: "ai-summaries", name: "AI record summaries", enabled: false, experimental: true }),
  );
}

seedFlags();

export function resetFlags(): void {
  seedFlags();
}
