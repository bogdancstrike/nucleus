/** Automation rules and runs, and calendar events. */


/**
 * Automations (§49).
 *
 * Three rules, chosen so the page's own distinctions are all exercisable: one
 * live rule that has fired, one that never has (the state the list has to
 * distinguish, and the reason the "Firing" column exists), and one somebody
 * else owns — which is the only way to assert that a control is *absent* for
 * a reader rather than merely disabled.
 */
export const automationRules: Record<string, unknown>[] = [];

export function automation(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    description: null,
    resource_type: "task",
    resource_label: "Tasks",
    resource_path: "/tasks",
    resource_exists: true,
    enabled: true,
    severity: "WARNING",
    condition_tree: {
      type: "group",
      conjunction: "AND",
      children1: {
        a: {
          type: "rule",
          properties: { field: "status", operator: "select_any_in", value: [["NEW"]] },
        },
      },
    },
    condition_text: "Status in ['NEW']",
    condition_count: 1,
    actions: [{ kind: "NOTIFY", recipients: { user_ids: [], role: "MANAGER", owner: true } }],
    action_summary: ["Notify people"],
    schedule: "*/15 * * * *",
    cooldown_minutes: 60,
    owner: { id: "user-1", name: "Ada Administrator" },
    last_triggered_at: "2026-09-07T09:00:00Z",
    trigger_count: 12,
    last_match_count: 4,
    created_at: "2026-08-01T09:00:00Z",
    updated_at: "2026-09-05T09:00:00Z",
    can_edit: true,
    ...overrides,
  };
}

export function seedAutomations(): void {
  automationRules.length = 0;
  automationRules.push(
    automation({ id: "rule-1", name: "New tasks need triage" }),
    automation({
      id: "rule-2",
      name: "Critical tickets breaching",
      resource_type: "ticket",
      resource_label: "Tickets",
      resource_path: "/tickets",
      severity: "CRITICAL",
      // Never fired: the state the list exists to distinguish from the one
      // above it.
      last_triggered_at: null,
      trigger_count: 0,
      action_summary: ["Notify people", "Raise a task"],
      actions: [
        { kind: "NOTIFY", recipients: { user_ids: [], role: "MANAGER", owner: false } },
        { kind: "TASK", title: "Follow up on {record}", priority: "HIGH" },
      ],
      cooldown_minutes: 0,
    }),
    automation({
      // A rule that outlived its dataset: paused by `--sync-automations`, and
      // the state the page has to *explain* rather than report as a fault.
      id: "rule-4",
      name: "Failed jobs in the last hour",
      resource_type: "job",
      resource_label: "job",
      resource_path: "",
      resource_exists: false,
      enabled: false,
      action_summary: [],
      trigger_count: 31,
    }),
    automation({
      id: "rule-3",
      name: "Somebody else's rule",
      enabled: false,
      owner: { id: "user-2", name: "Mara Manager" },
      can_edit: false,
      trigger_count: 3,
    }),
  );
}

seedAutomations();

export function resetAutomations(): void {
  seedAutomations();
}

/** One evaluation, as `services/workflows.evaluate` returns it. */
export function automationRun(
  ruleId: string,
  dryRun: boolean,
  overrides: Record<string, unknown> = {},
): Record<string, unknown> {
  return {
    id: `run-${ruleId}-${dryRun ? "dry" : "live"}`,
    rule_id: ruleId,
    dry_run: dryRun,
    started_at: "2026-09-08T09:00:00Z",
    finished_at: "2026-09-08T09:00:02Z",
    matched: 3,
    fired: 2,
    suppressed: 1,
    deferred: 0,
    error: null,
    capped: false,
    sample: [
      {
        record: "TSK-00001 Review the handbook",
        record_id: "task-1",
        path: "/tasks/task-1",
        state: dryRun ? "WOULD FIRE" : "FIRED",
        actions: [{ kind: "NOTIFY", ok: true, detail: "notified 2" }],
      },
      {
        record: "TSK-00002 Chase the invoice",
        record_id: "task-2",
        path: "/tasks/task-2",
        state: "SUPPRESSED",
        since: "2026-09-08T08:30:00Z",
        actions: [],
      },
    ],
    by_action: { NOTIFY: { ok: 2, failed: 0 } },
    triggered_by: "Ada Administrator",
    ...overrides,
  };
}

/**
 * The calendar (§19).
 *
 * A fixed window rather than "whatever today is": the page asks for a range it
 * computes from the address, and a fixture keyed on the real clock would make
 * every assertion depend on the day the suite ran. The handler answers any
 * window with the same events, which is what lets a test say "March 2026" and
 * mean it.
 *
 * The events are chosen so the page's own distinctions are exercisable: one
 * this reader organises, one they were invited to and have *not answered*, one
 * that clashes with it, one recurring series, one all-day marker, and one
 * cancelled.
 */
export const calendarEvents: Record<string, unknown>[] = [];

export function occurrence(overrides: Record<string, unknown>): Record<string, unknown> {
  const start =
    typeof overrides["starts_at"] === "string"
      ? overrides["starts_at"]
      : "2026-03-10T09:00:00Z";
  return {
    description: null,
    category: "MEETING",
    status: "CONFIRMED",
    location: "Room Aurora (4)",
    all_day: false,
    organizer: { id: "user-1", name: "Ada Administrator" },
    project_id: null,
    task_id: null,
    participants: [
      {
        user_id: "user-1",
        name: "Ada Administrator",
        email: "admin@nucleus.example",
        initials: "AA",
        response: "ACCEPTED",
      },
    ],
    recurrence: null,
    recurrence_until: null,
    recurrence_text: "",
    reminder_minutes: null,
    color: "#5b5bd6",
    involves_me: true,
    my_response: "ACCEPTED",
    can_edit: true,
    day: start.slice(0, 10),
    minutes: 60,
    is_occurrence: false,
    clashes_with: [],
    ...overrides,
  };
}

export function seedCalendar(): void {
  calendarEvents.length = 0;
  calendarEvents.push(
    occurrence({
      id: "event-1:2026-03-10T09:00:00+00:00",
      event_id: "event-1",
      title: "Delivery review",
      starts_at: "2026-03-10T09:00:00Z",
      ends_at: "2026-03-10T10:00:00Z",
      description: "Agenda is on the project page.",
      // Clashes with the standup below — named, because "1 conflict" is a hunt.
      clashes_with: ["Morning standup"],
    }),
    occurrence({
      id: "event-2:2026-03-10T09:30:00+00:00",
      event_id: "event-2",
      title: "Morning standup",
      starts_at: "2026-03-10T09:30:00Z",
      ends_at: "2026-03-10T09:45:00Z",
      minutes: 15,
      // Invited and unanswered: the state the header count exists for.
      my_response: "NEEDS_ACTION",
      can_edit: false,
      organizer: { id: "user-2", name: "Mara Manager" },
      clashes_with: ["Delivery review"],
    }),
    occurrence({
      id: "event-3:2026-03-12T14:00:00+00:00",
      event_id: "event-3",
      title: "Weekly sync",
      starts_at: "2026-03-12T14:00:00Z",
      ends_at: "2026-03-12T14:30:00Z",
      minutes: 30,
      recurrence: { freq: "WEEKLY", interval: 1, byday: ["TH"] },
      recurrence_until: "2026-06-30T00:00:00Z",
      recurrence_text: "every week on Thursday, until 2026-06-30",
      is_occurrence: true,
    }),
    occurrence({
      id: "event-4:2026-03-16T00:00:00+00:00",
      event_id: "event-4",
      title: "Public holiday",
      category: "HOLIDAY",
      starts_at: "2026-03-16T00:00:00Z",
      ends_at: "2026-03-17T00:00:00Z",
      all_day: true,
      minutes: 1440,
      location: null,
    }),
    occurrence({
      id: "event-5:2026-03-11T11:00:00+00:00",
      event_id: "event-5",
      title: "Cancelled workshop",
      status: "CANCELLED",
      starts_at: "2026-03-11T11:00:00Z",
      ends_at: "2026-03-11T12:00:00Z",
      involves_me: false,
      my_response: null,
    }),
  );
}

seedCalendar();

export function resetCalendar(): void {
  seedCalendar();
}
