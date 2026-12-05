/** Time entries, approvals, SLA targets and forms behind the decision handlers, with the call log tests read. */

import type { Approval, ApprovalDetail, ChangeRule } from "@/api/approvals";
import type { FormDetail, FormField, Submission } from "@/api/forms";
import type { BusinessCalendar, SlaPolicy } from "@/api/sla";
import type { TimeEntry, Week } from "@/api/time";

export const DAYS = ["2026-11-09", "2026-11-10", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-14", "2026-11-15"];

export const at = "2026-11-12T10:00:00Z";

export function timeEntry(partial: Partial<TimeEntry> & { id: string }): TimeEntry {
  return {
    user_id: "user-1", user_name: "Ada Administrator", subject_type: "task", subject_id: "task-1",
    subject_label: "TSK-00001 · Ship the thing", link: "/tasks/task-1", project_id: null, customer_id: null,
    work_date: DAYS[0]!, started_at: null, ended_at: null, minutes: 60, elapsed_seconds: null, running: false,
    note: "", billable: true, source: "MANUAL", ...partial,
  };
}

export function approval(partial: Partial<Approval> & { id: string }): Approval {
  return {
    reference: `APR-${partial.id.padStart(5, "0")}`, kind: "access", kind_label: "Access requests", icon: "key",
    status: "PENDING", title: "Access: View audit logs", summary: "I investigate complaints",
    requester: { id: "user-9", name: "Uma User", avatar_url: null, job_title: "Support" }, assignee: null,
    decided_by: null, subject_type: "permission", subject_id: "audit.view", subject_label: "View audit logs",
    link: "/admin/audit", created_at: at, due_at: "2026-11-13T10:00:00Z", decided_at: null, decision_comment: "",
    age_hours: 3, due_in_hours: 21, standing: "ok", can_decide: true, can_withdraw: false, mine: false, ...partial,
  };
}

export const state = {
  running: null as TimeEntry | null,
  entries: [] as TimeEntry[],
  sheet: "DRAFT" as Week["timesheet"]["status"],
  approvals: [] as Approval[],
  rules: [] as ChangeRule[],
  policies: [] as SlaPolicy[],
  calendars: [] as BusinessCalendar[],
  forms: [] as FormDetail[],
  submissions: [] as Submission[],
};

export const decisionCalls: { method: string; path: string; body: unknown }[] = [];

export function resetDecisions(): void {
  decisionCalls.length = 0;
  state.running = null;
  state.sheet = "DRAFT";
  state.entries = [
    timeEntry({ id: "e1", work_date: DAYS[0], minutes: 90, source: "TIMER", started_at: "2026-11-09T08:00:00Z", ended_at: "2026-11-09T09:30:00Z", note: "Pairing" }),
    timeEntry({ id: "e2", work_date: DAYS[1], minutes: 120, subject_type: "ticket", subject_id: "ticket-1", subject_label: "TIC-00001 · Login fails", link: "/tickets/ticket-1", billable: false }),
    timeEntry({ id: "e3", work_date: DAYS[2], minutes: 45, source: "GRID" }),
  ];
  state.approvals = [
    approval({ id: "1" }),
    approval({ id: "2", kind: "timesheet", kind_label: "Timesheets", icon: "clock", title: "Timesheet · week of 02 Nov 2026 · 38.0 h", standing: "overdue", due_in_hours: -30 }),
    approval({ id: "3", kind: "change", kind_label: "Change requests", icon: "pen", title: "Change ORD-00001: total", standing: "due_soon", due_in_hours: 2 }),
    approval({ id: "4", title: "Mine", mine: true, can_decide: false, can_withdraw: true, requester: { id: "user-1", name: "Ada Administrator", avatar_url: null, job_title: null } }),
  ];
  state.rules = [{ id: "r1", name: "Critical needs a lead", description: "", resource_type: "ticket", field: "priority", operator: "EQUALS", value: "CRITICAL", active: true, created_at: at }];
  state.calendars = [{
    id: "cal-1", name: "Berlin office hours", timezone: "Europe/Berlin", is_default: true, weekly_minutes: 2400, used_by: 1, updated_at: at,
    hours: { mon: [["09:00", "17:00"]], tue: [["09:00", "17:00"]], wed: [["09:00", "17:00"]], thu: [["09:00", "17:00"]], fri: [["09:00", "17:00"]], sat: [], sun: [] },
    holidays: [{ date: "2026-12-25", name: "Christmas Day" }],
  }];
  state.policies = [
    {
      id: "pol-1", name: "Strategic accounts", description: "Fastest answers", position: 1, active: true,
      conditions: { segments: ["STRATEGIC"], customer_ids: ["cus-1"] }, calendar_id: null, calendar_name: null,
      targets: { CRITICAL: { first_response: 15, resolution: 240 }, NORMAL: { first_response: 120, resolution: 1440 } },
      pause_statuses: ["WAITING_CUSTOMER"], escalations: [{ at_percent: 75, action: "NOTIFY", target: "assignee" }, { at_percent: 150, action: "RAISE_PRIORITY" }],
      covered_open: 12, breached_open: 3, updated_at: at,
    },
    {
      id: "pol-2", name: "Standard support", description: "Everything else", position: 2, active: true,
      conditions: {}, calendar_id: "cal-1", calendar_name: "Berlin office hours",
      targets: { NORMAL: { first_response: 480, resolution: 4800 } }, pause_statuses: [], escalations: [],
      covered_open: 40, breached_open: 0, updated_at: at,
    },
  ];
  const fields: FormField[] = [
    { id: "intro", type: "heading", label: "About you" },
    { id: "email", type: "email", label: "Your email", required: true },
    { id: "subject", type: "text", label: "What is wrong?", required: true, map_to: "subject" },
    { id: "area", type: "select", label: "Area", options: ["Billing", "Other"] },
    { id: "other", type: "text", label: "Which area?", visible_when: { field: "area", equals: "Other" } },
  ];
  state.forms = [{
    id: "form-1", name: "Customer support request", slug: "support", description: "Tell us", target: "ticket",
    status: "PUBLISHED", visibility: "PUBLIC", submission_count: 2, owner: "Mara Manager", public_path: "/f/support",
    updated_at: at, created_at: at, field_count: 4, last_week: 2, failed: 1, fields,
    settings: { visibility: "PUBLIC", confirmation: "Thanks!", notify_user_ids: [], captcha: true, rate_limit_per_hour: 10, defaults: { priority: "HIGH" }, submit_label: "Send request" },
    targets: TARGETS, can_manage: true,
  }];
  state.submissions = [
    { id: "s1", reference: "SUB-00001", status: "CONVERTED", created_at: at, record_type: "ticket", record_id: "ticket-1", record_label: "TIC-00001", record_path: "/tickets/ticket-1", error: "", submitter_email: "dana@example.com", answers: [{ id: "email", label: "Your email", value: "dana@example.com" }, { id: "tags", label: "Tags", value: ["a", "b"] }] },
    { id: "s2", reference: "SUB-00002", status: "FAILED", created_at: at, record_type: null, record_id: null, record_label: null, record_path: null, error: "Subject is required.", submitter_email: null, answers: [] },
  ];
}

export const TARGETS = [
  { key: "ticket", label: "Tickets", fields: [
    { name: "subject", label: "Subject", kind: "text", required: true, choices: [], references: "" },
    { name: "description", label: "Description", kind: "text", required: false, choices: [], references: "" },
    { name: "priority", label: "Priority", kind: "enum", required: false, choices: ["LOW", "NORMAL", "HIGH", "CRITICAL"], references: "" },
  ] },
  { key: "task", label: "Tasks", fields: [
    { name: "title", label: "Title", kind: "text", required: true, choices: [], references: "" },
  ] },
];

resetDecisions();

export function week(): Week {
  const rows = new Map<string, Week["rows"][number]>();
  const totals: Record<string, number> = Object.fromEntries(DAYS.map((d) => [d, 0]));
  for (const entry of state.entries) {
    const key = `${entry.subject_type}:${entry.subject_id}`;
    const row = rows.get(key) ?? { subject_type: entry.subject_type, subject_id: entry.subject_id!, label: entry.subject_label, link: entry.link,
      cells: Object.fromEntries(DAYS.map((d) => [d, 0])), fixed: Object.fromEntries(DAYS.map((d) => [d, 0])), total: 0, billable_minutes: 0 };
    row.cells[entry.work_date!] = (row.cells[entry.work_date!] ?? 0) + entry.minutes;
    if (entry.source !== "GRID") row.fixed[entry.work_date!] = (row.fixed[entry.work_date!] ?? 0) + entry.minutes;
    row.total += entry.minutes;
    if (entry.billable) row.billable_minutes += entry.minutes;
    totals[entry.work_date!] = (totals[entry.work_date!] ?? 0) + entry.minutes;
    rows.set(key, row);
  }
  const total = state.entries.reduce((sum, e) => sum + e.minutes, 0);
  const locked = state.sheet === "SUBMITTED" || state.sheet === "APPROVED";
  return {
    user: { id: "user-1", name: "Ada Administrator" }, week_start: DAYS[0]!, previous_week: "2026-11-02", next_week: "2026-11-16",
    days: DAYS, rows: [...rows.values()], day_totals: totals, total_minutes: total,
    billable_minutes: state.entries.filter((e) => e.billable).reduce((s, e) => s + e.minutes, 0), entries: state.entries,
    timesheet: { id: "sheet-1", week_start: DAYS[0]!, status: state.sheet, submitted_at: state.sheet === "DRAFT" ? null : at, decided_at: null,
      decision_comment: state.sheet === "REJECTED" ? "Split the review" : "", approval_id: state.sheet === "DRAFT" ? null : "2" },
    locked, can_edit: !locked, can_submit: !locked && total > 0,
  };
}

export async function body(request: Request): Promise<Record<string, unknown>> {
  try { return (await request.json()) as Record<string, unknown>; } catch { return {}; }
}

export function record(method: string, path: string, payload: unknown) {
  decisionCalls.push({ method, path, body: payload });
}

export function detail(item: Approval): ApprovalDetail {
  return {
    ...item,
    history: [{ at, action: "SUBMITTED", actor_id: "user-9", actor_label: item.requester?.name ?? "", comment: item.summary },
      ...(item.status !== "PENDING" ? [{ at, action: item.status, actor_id: "user-1", actor_label: "Ada Administrator", comment: item.decision_comment }] : [])],
    payload: {},
    details: item.kind === "timesheet"
      ? { facts: [{ label: "Total", value: "38.0 h" }], days: DAYS.map((date, i) => ({ date, minutes: i < 5 ? 450 : 0 })), subjects: [{ label: "TSK-1", minutes: 600 }] }
      : item.kind === "change" ? { changes: [{ field: "total", before: 1000, after: 60000 }] }
      : { facts: [{ label: "Permission", value: "View audit logs" }] },
  };
}
