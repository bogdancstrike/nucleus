/** Mocked API: timesheets and approvals. */

import type { ChangeRule } from "@/api/approvals";
import type { TimeEntry } from "@/api/time";
import { http, HttpResponse } from "msw";
import { approval, at, body, detail, record, state, timeEntry, week } from "./decisionsFixtures";

export const timeApprovalHandlers = [
  http.get("/platform/meta/permissions", () => HttpResponse.json({
    groups: [
      { name: "Operations", permissions: [{ code: "audit.view", label: "View audit logs" }, { code: "logs.view", label: "View system logs" }] },
      { name: "Time & decisions", permissions: [{ code: "time.track", label: "Track and submit own time" }] },
    ],
    total: 3,
  })),
  // ── time ──
  http.get("/platform/api/time/timer", () => HttpResponse.json({ running: state.running, today_minutes: 135 })),
  http.post("/platform/api/time/timer", async ({ request }) => {
    const payload = await body(request);
    record("POST", "timer", payload);
    const stopped = state.running ? { ...state.running, running: false, minutes: 12 } : null;
    state.running = timeEntry({ id: "run-1", running: true, source: "TIMER", subject_type: payload["subject_type"] as never,
      subject_id: payload["subject_id"] as string, subject_label: "TSK-00001 · Ship the thing", started_at: new Date(Date.now() - 65_000).toISOString(), elapsed_seconds: 65 });
    return HttpResponse.json({ running: state.running, stopped });
  }),
  http.post("/platform/api/time/timer/stop", async ({ request }) => {
    record("POST", "stop", await body(request));
    if (!state.running) return HttpResponse.json({ error: "not_found", message: "No timer is running." }, { status: 404 });
    const stopped = { ...state.running, running: false, minutes: 12 };
    state.running = null;
    return HttpResponse.json({ running: null, stopped });
  }),
  http.get("/platform/api/time/week", () => HttpResponse.json(week())),
  http.put("/platform/api/time/cell", async ({ request }) => {
    const payload = await body(request);
    record("PUT", "cell", payload);
    if (Number(payload["minutes"]) === 999) return HttpResponse.json({ error: "conflict", message: "Too low" }, { status: 409 });
    state.entries.push(timeEntry({ id: `g${state.entries.length}`, work_date: payload["date"] as string, minutes: Number(payload["minutes"]), source: "GRID" }));
    return HttpResponse.json(week());
  }),
  http.post("/platform/api/time/submit", async ({ request }) => {
    record("POST", "submit", await body(request));
    state.sheet = "SUBMITTED";
    return HttpResponse.json(week());
  }),
  http.get("/platform/api/time/entries", ({ request }) => {
    const params = new URL(request.url).searchParams;
    const billable = params.get("billable");
    const items = state.entries.filter((e) => !billable || String(e.billable) === billable);
    return HttpResponse.json({ items, total: items.length, page: 1, page_size: 25, total_minutes: items.reduce((s, e) => s + e.minutes, 0) });
  }),
  http.post("/platform/api/time/entries", async ({ request }) => {
    const payload = await body(request);
    record("POST", "entries", payload);
    const created = timeEntry({ id: `m${state.entries.length}`, ...(payload as Partial<TimeEntry>), minutes: Number(payload["minutes"] ?? 60) });
    state.entries.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.put("/platform/api/time/entries/:id", async ({ request, params }) => {
    const payload = await body(request);
    record("PUT", `entries/${String(params["id"])}`, payload);
    const found = state.entries.find((e) => e.id === params["id"]);
    if (found) Object.assign(found, payload);
    return HttpResponse.json(found);
  }),
  http.delete("/platform/api/time/entries/:id", ({ params }) => {
    record("DELETE", `entries/${String(params["id"])}`, null);
    state.entries = state.entries.filter((e) => e.id !== params["id"]);
    return HttpResponse.json({ id: params["id"], removed: true });
  }),
  http.get("/platform/api/time/team", () => HttpResponse.json({
    week_start: "2026-11-02", previous_week: "2026-10-26", next_week: "2026-11-09",
    items: [
      { user: { id: "user-2", name: "Otto Operator", avatar_url: null, job_title: "Operator" }, total_minutes: 2160, billable_minutes: 1500, status: "SUBMITTED", approval_id: "2", submitted_at: at },
      { user: { id: "user-3", name: "Ana Analyst", avatar_url: null, job_title: "Analyst" }, total_minutes: 1800, billable_minutes: 1200, status: "APPROVED", approval_id: null, submitted_at: at },
    ],
    counts: { SUBMITTED: 1, APPROVED: 1 },
  })),
  http.get("/platform/api/time/report", ({ request }) => {
    const group = new URL(request.url).searchParams.get("group_by") ?? "project";
    return HttpResponse.json({
      group_by: group, can_see_everyone: true, people: null, total_minutes: 600, billable_minutes: 420,
      items: [{ key: "p1", label: "Atlas migration", minutes: 400, billable_minutes: 300, entries: 6 }, { key: null, label: "Unassigned", minutes: 200, billable_minutes: 120, entries: 2 }],
    });
  }),
  http.get("/platform/api/time/export", ({ request }) => {
    record("GET", "export", new URL(request.url).searchParams.get("format"));
    return new HttpResponse("Date,Hours\n", { headers: { "Content-Type": "text/csv", "Content-Disposition": 'attachment; filename="time.csv"' } });
  }),
  http.get("/platform/api/time/subjects", ({ request }) => {
    const q = new URL(request.url).searchParams.get("q") ?? "";
    return HttpResponse.json({ items: [
      { subject_type: "task", subject_id: "task-1", label: "TSK-00001 · Ship the thing", recent: !q },
      { subject_type: "ticket", subject_id: "ticket-1", label: "TIC-00001 · Login fails", recent: false },
    ] });
  }),
  http.get("/platform/api/time/on", () => HttpResponse.json({ total_minutes: 300, my_minutes: 90, entries: state.entries.slice(0, 2) })),
  // ── approvals ──
  http.get("/platform/api/approvals", ({ request }) => {
    const params = new URL(request.url).searchParams;
    const scope = params.get("scope") ?? "inbox";
    const kind = params.get("kind");
    let items = state.approvals.filter((a) =>
      scope === "inbox" ? a.status === "PENDING" && a.can_decide : scope === "mine" ? a.mine : scope === "history" ? a.status !== "PENDING" : true);
    if (kind) items = items.filter((a) => a.kind === kind);
    return HttpResponse.json({
      items, total: items.length, page: 1, page_size: 20, pages: 1, scope,
      facets: { kind: { access: 2, timesheet: 1, change: 1 }, requester: [{ id: "user-9", name: "Uma User", count: 3 }] },
      kinds: [
        { kind: "access", label: "Access requests", icon: "key", can_decide: true, sla_hours: 24 },
        { kind: "timesheet", label: "Timesheets", icon: "clock", can_decide: true, sla_hours: 48 },
      ],
      counts: { inbox: state.approvals.filter((a) => a.status === "PENDING" && a.can_decide).length, overdue: 1, mine_pending: 1 },
    });
  }),
  http.get("/platform/api/approvals/rules", () => HttpResponse.json({
    items: state.rules, operators: ["ANY", "EQUALS", "IN", "GT", "LT"], can_manage: true,
    catalogue: [{ resource_type: "ticket", label: "Tickets", fields: [{ name: "priority", label: "Priority", kind: "enum", choices: ["LOW", "HIGH", "CRITICAL"] }, { name: "subject", label: "Subject", kind: "text", choices: [] }] },
      { resource_type: "order", label: "Orders", fields: [{ name: "total", label: "Total", kind: "number", choices: [] }] }],
  })),
  http.post("/platform/api/approvals/rules", async ({ request }) => {
    const payload = await body(request);
    record("POST", "rules", payload);
    const rule = { id: `r${state.rules.length + 1}`, description: "", active: true, created_at: at, ...(payload as Partial<ChangeRule>) } as ChangeRule;
    state.rules.push(rule);
    return HttpResponse.json(rule, { status: 201 });
  }),
  http.put("/platform/api/approvals/rules/:id", async ({ request, params }) => {
    const payload = await body(request);
    record("PUT", `rules/${String(params["id"])}`, payload);
    const rule = state.rules.find((r) => r.id === params["id"])!;
    Object.assign(rule, payload);
    return HttpResponse.json(rule);
  }),
  http.delete("/platform/api/approvals/rules/:id", ({ params }) => {
    record("DELETE", `rules/${String(params["id"])}`, null);
    state.rules = state.rules.filter((r) => r.id !== params["id"]);
    return HttpResponse.json({ id: params["id"], removed: true });
  }),
  http.post("/platform/api/approvals/access", async ({ request }) => {
    const payload = await body(request);
    record("POST", "access", payload);
    return HttpResponse.json({ ...approval({ id: "9", mine: true }), already_pending: false }, { status: 201 });
  }),
  http.post("/platform/api/approvals/bulk", async ({ request }) => {
    const payload = await body(request);
    record("POST", "bulk", payload);
    const ids = payload["ids"] as string[];
    for (const item of state.approvals) if (ids.includes(item.id)) item.status = payload["decision"] === "approve" ? "APPROVED" : "REJECTED";
    return HttpResponse.json({ decided: ids.length - 1, failed: 1, results: [...ids.slice(1).map((id) => ({ id, ok: true })), { id: ids[0], ok: false, error: "Already decided" }] });
  }),
  http.get("/platform/api/approvals/:id", ({ params }) => {
    const item = state.approvals.find((a) => a.id === params["id"]);
    return item ? HttpResponse.json(detail(item)) : HttpResponse.json({ error: "not_found", message: "Nope" }, { status: 404 });
  }),
  http.post("/platform/api/approvals/:id/decision", async ({ request, params }) => {
    const payload = await body(request);
    record("POST", `decision/${String(params["id"])}`, payload);
    const item = state.approvals.find((a) => a.id === params["id"])!;
    item.status = payload["decision"] === "approve" ? "APPROVED" : "REJECTED";
    item.decision_comment = typeof payload["comment"] === "string" ? payload["comment"] : "";
    item.can_decide = false;
    item.standing = "decided";
    return HttpResponse.json(detail(item));
  }),
  http.post("/platform/api/approvals/:id/withdraw", ({ params }) => {
    record("POST", `withdraw/${String(params["id"])}`, null);
    const item = state.approvals.find((a) => a.id === params["id"])!;
    item.status = "WITHDRAWN";
    item.can_withdraw = false;
    return HttpResponse.json(detail(item));
  }),
];
